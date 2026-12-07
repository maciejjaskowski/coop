"""Pydantic models -- one per on-disk file shape (ADR 0021), used both for
request/response validation at the API boundary and when reading/writing
these files from disk. `extra="allow"` throughout: a file predating a field
added here, or carrying a field this server doesn't know about yet, still
validates and round-trips instead of being rejected outright -- the goal is
catching genuinely malformed data, not refusing anything not explicitly
enumerated (that tradeoff is still the no-schema-era behavior ADR 0021
intentionally keeps for forward/backward compatibility).

A leaf module (ADR 0025): nothing it needs lives anywhere else in this
package.
"""

from __future__ import annotations

from typing import Any, TypeVar

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

_ModelT = TypeVar("_ModelT", bound=BaseModel)


def _drop_invalid(raw: object, model: type[_ModelT]) -> list[_ModelT]:
    # Per-entry tolerance: one malformed element (e.g. a comment missing
    # `text`) must not fail the whole containing list, let alone the whole
    # DocState -- that would resurrect the exact "one bad leaf node nukes an
    # entire doc" failure mode ADR 0021 exists to avoid, just moved from
    # "file" granularity to "nested entry" granularity. Used as a `mode="before"`
    # field validator everywhere a list of sub-models is read from disk, so
    # pydantic only ever validates entries that already parsed on their own.
    if not isinstance(raw, list):
        return []
    valid: list[_ModelT] = []
    for entry in raw:
        try:
            valid.append(model.model_validate(entry))
        except ValidationError:
            continue
    return valid


def _drop_invalid_replies(raw: object) -> list[AnyReply]:
    # Same per-entry tolerance as _drop_invalid, but for the `replies` field's
    # ReplyEntry | str union -- a bare string is a valid (legacy) entry on its
    # own, not something to validate against ReplyEntry first.
    if not isinstance(raw, list):
        return []
    valid: list[AnyReply] = []
    for entry in raw:
        if isinstance(entry, str):
            valid.append(entry)
            continue
        try:
            valid.append(ReplyEntry.model_validate(entry))
        except ValidationError:
            continue
    return valid


class CommentEntry(BaseModel):
    """One entry in a section/item's own `comments` array (browser-authored)."""

    model_config = ConfigDict(extra="allow")
    id: str | None = None
    text: str
    ts: str | None = None
    agent_state: str | None = None
    agent_state_ts: str | None = None


class EvidenceItem(BaseModel):
    """One piece of evidence on a reply (ADR 0055): a link and/or a section id,
    with an optional short quote. At least one of `url` and `section_id`."""

    model_config = ConfigDict(extra="allow")
    url: str | None = None
    section_id: str | None = None
    quote: str | None = None

    @model_validator(mode="after")
    def _needs_a_source(self):
        if not bool(self.url) and not bool(self.section_id):
            raise ValueError("evidence needs url or section_id")
        return self


class ReplyEntry(BaseModel):
    """One entry in a section/item's own `replies` array (Claude Code-authored).

    `id` is optional: a reply predating the id field has none -- that's the
    "foreign/legacy reply" case from ADR 0014, kept parseable but never
    counted as read/unread (see collect_reply_ids in storage.py).
    """

    model_config = ConfigDict(extra="allow")
    id: str | None = None
    text: str
    ts: str | None = None
    # `None` (the default): an ordinary reply, unchanged from before this
    # field existed. `"thinking"`: a reply the hub UI should render
    # collapsed-by-default but user-expandable (see adr/0047). Explicit per
    # repo convention rather than relying on this class's own
    # `extra="allow"` escape hatch.
    kind: str | None = None
    evidence: list[EvidenceItem] | None = None

    @field_validator("evidence", mode="before")
    @classmethod
    def _filter_evidence(cls, value):
        if value is None:
            return None
        return _drop_invalid(value, EvidenceItem)


# The other ADR-0014 legacy shape: a doc from an even older template storing
# a reply as a bare string instead of a {id, text, ts} object. Modeled
# explicitly as a supported union member (per ADR 0021) rather than silently
# duck-typed away.
AnyReply = ReplyEntry | str


class AwaitingUserInput(BaseModel):
    """The `awaiting_user_input` field on a DocTarget (ADR 0033): an agent
    sets `active=True` (with an optional short `note`) to signal "I need
    your input/decision here" -- independent of `implementation_status`,
    since an agent can be mid-work AND waiting on the user at the same time.
    Clearable either by the agent itself or, unlike `implementation_status`,
    directly from the browser via `POST /api/awaiting/clear`.
    """

    model_config = ConfigDict(extra="allow")
    active: bool = False
    note: str | None = None


class HistoryEntry(BaseModel):
    """ADR 0009, author added by ADR 0050."""

    model_config = ConfigDict(extra="allow")
    html: str = ""
    ts: str | None = None
    author: str | None = None


class DocTarget(BaseModel):
    """A commentable node in state.json: a section, item, or tab pane.

    Items/tabs nest recursively (see storage.py's _walk_targets). Every field
    but `id` is optional so an older doc, or a node that never got a
    particular feature (status, tags, nested items), still validates. A
    malformed comment, reply, item, or tab anywhere in the tree is dropped
    (see _drop_invalid* above), not propagated as a failure of this whole
    node or its ancestors.
    """

    model_config = ConfigDict(extra="allow")
    id: str
    title: str | None = None
    html: str | None = None
    html_author: str | None = None
    html_ts: str | None = None
    history: list[HistoryEntry] | None = None
    comments: list[CommentEntry] = Field(default_factory=list)
    replies: list[AnyReply] = Field(default_factory=list)
    tags: list[str] | None = None
    discussion_status: str | None = None
    implementation_status: str | None = None
    awaiting_user_input: "AwaitingUserInput | None" = None
    resolved: bool | None = None
    resolved_ts: str | None = None
    items: list["DocTarget"] | None = None
    tabs: list["DocTarget"] | None = None

    @field_validator("comments", mode="before")
    @classmethod
    def _filter_comments(cls, value):
        return _drop_invalid(value, CommentEntry)

    @field_validator("replies", mode="before")
    @classmethod
    def _filter_replies(cls, value):
        return _drop_invalid_replies(value)

    @field_validator("items", "tabs", mode="before")
    @classmethod
    def _filter_children(cls, value):
        if value is None:
            return None
        return _drop_invalid(value, cls)


DocTarget.model_rebuild()


class SharedNote(BaseModel):
    """A doc's single `shared_note` field (ADR 0036) -- the structural
    inverse of a notes.json entry (ADR 0034): the agent must always read
    this, but is never notified when it changes (no comments.jsonl line is
    written for an edit). Browser-edited only, via `PUT /api/shared-note`.
    """

    model_config = ConfigDict(extra="allow")
    text: str = ""
    updated_ts: str | None = None


class SharedNoteProposal(BaseModel):
    """Shape of a doc's `shared_note_proposal.json` sidecar (ADR 0041) --
    the agent's proposed replacement text for `shared_note`, pending the
    user's review. Deliberately not a field on `DocState`: this never
    round-trips through `state.json`, only through its own sidecar file.
    """

    model_config = ConfigDict(extra="allow")
    text: str = ""
    proposed_ts: str | None = None


class DocState(BaseModel):
    """The full shape of a doc's state.json. A malformed section is dropped
    (see _drop_invalid above), not a reason to fail the whole doc.
    """

    model_config = ConfigDict(extra="allow")
    title: str | None = None
    version: int | None = None
    group: str | None = None
    sections: list[DocTarget] = Field(default_factory=list)
    shared_note: SharedNote | None = None

    @field_validator("sections", mode="before")
    @classmethod
    def _filter_sections(cls, value):
        return _drop_invalid(value, DocTarget)


class ListenerEntry(BaseModel):
    """One entry in a doc's or group's listeners.json."""

    model_config = ConfigDict(extra="allow")
    agent_id: str
    registered_at: str | None = None
    last_seen: str | None = None


class ActionEntry(BaseModel):
    """One entry in a doc's or group's actions.json (and DEFAULT_ACTIONS)."""

    model_config = ConfigDict(extra="allow")
    id: str
    label: str
    text: str


class ReadState(BaseModel):
    """The full shape of a doc's read_state.json."""

    model_config = ConfigDict(extra="allow")
    read_ids: list[str] = Field(default_factory=list)


class NoteEntry(BaseModel):
    """One entry in a doc's own notes.json (ADR 0034) -- a browser-authored,
    browser-only user note: created/edited/deleted exclusively through
    routes_notes.py's CRUD endpoints, never read or written by any
    agent-facing code path (not state.json, not any /api/reply-family
    endpoint, not SKILL.md's instructions). `body` is raw markdown text --
    rendering it is the browser's job, this model never touches HTML.
    """

    model_config = ConfigDict(extra="allow")
    id: str
    title: str
    body: str = ""
    created_ts: str
    updated_ts: str


TASK_AGENT_STATUSES = ("new", "in-progress", "review")
TASK_STATUSES = TASK_AGENT_STATUSES + ("done",)


class TaskEntry(BaseModel):
    """One entry in a doc's own tasks.json (ADR 0039) -- a unit of work the
    agent recognizes needs doing while working a doc thread. `status` moves
    new -> in-progress -> review exclusively through agent-facing endpoints
    (`POST /api/tasks`, `POST /api/tasks/{id}/status`); only
    `POST /api/tasks/{id}/complete` (browser-only) may ever set it to
    `done` -- see routes_tasks.py for the enforcement, this model itself
    doesn't restrict the value so a round-trip through disk never fails
    validation.
    """

    model_config = ConfigDict(extra="allow")
    id: str
    name: str
    status: str = "new"
    source_doc: str
    created_ts: str
    updated_ts: str


class TaskDoneLine(BaseModel):
    """The "task_done" control line appended to comments.jsonl by
    `POST /api/tasks/{id}/complete` (ADR 0039) -- mirrors StopListeningLine's
    shape/tagging convention (including `template_version`, ADR 0038) so an
    already-running agent session discovers the status change through its
    existing `tail -F` watch on that doc's comments.jsonl, with no extra
    polling.
    """

    model_config = ConfigDict(extra="allow")
    type: str = "task_done"
    doc: str
    task_id: str
    id: str
    ts: str
    template_version: int | None = None
    shared_note: str | None = None


class CreateTaskRequest(BaseModel):
    """Body for POST /api/tasks (ADR 0039) -- agent-initiated task creation.
    `id`/`status` (always "new")/`created_ts`/`updated_ts` are always
    server-generated, never caller-supplied, same convention as
    PostSectionRequest. `agent_id` is accepted for parity with the other
    agent-initiated endpoints but is not currently used to record metrics
    (task creation isn't a reply to a comment, so ADR 0031's latency-from-
    comment measurement doesn't apply).
    """

    doc: str | None = None
    name: str | None = None
    agent_id: str | None = None


class SetTaskStatusRequest(BaseModel):
    """Body for POST /api/tasks/{id}/status (ADR 0039) -- agent-facing status
    transition. `status` must be one of TASK_AGENT_STATUSES
    ("new"/"in-progress"/"review"); a caller that sends "done" here is
    rejected with 400 -- only `POST /api/tasks/{id}/complete` may set that
    value.
    """

    doc: str | None = None
    status: str | None = None


class CompleteTaskRequest(BaseModel):
    """Body for POST /api/tasks/{id}/complete (ADR 0039) -- the only route
    that may ever set a task's status to "done". Browser-initiated only, same
    family as PutNoteRequest/ClearAwaitingRequest.
    """

    doc: str | None = None


class GroupEvent(BaseModel):
    """One line in a group's events.jsonl."""

    model_config = ConfigDict(extra="allow")
    type: str
    group: str
    slug: str
    title: str | None = None
    id: str
    ts: str


class TagRequestLine(BaseModel):
    """The "tag_request" control line appended to comments.jsonl by /api/tags.

    `template_version` (not `version` -- DocState's own `version` field means
    something unrelated, see storage.template_version's docstring) is the
    _template/doc.html header version in effect at the moment this line was
    appended, so a long-running agent session can notice a jump in-stream and
    know its view of the protocol may be stale. Optional: a line appended
    before this field existed, or when the template's version marker
    couldn't be found, simply omits it.

    `shared_note` (ADR 0043) is a snapshot of the doc's current
    `shared_note.text`, same optional/omit-when-absent convention as
    `template_version`. See CommentLine's docstring for why every
    comments.jsonl line carries this now.
    """

    model_config = ConfigDict(extra="allow")
    type: str = "tag_request"
    doc: str
    section_id: str
    tags: list[str]
    id: str
    ts: str
    template_version: int | None = None
    shared_note: str | None = None


class StopListeningLine(BaseModel):
    """The "stop_listening" control line appended to comments.jsonl. See
    TagRequestLine's docstring for `template_version` and `shared_note`.
    """

    model_config = ConfigDict(extra="allow")
    type: str = "stop_listening"
    doc: str
    agent_id: str
    id: str
    ts: str
    template_version: int | None = None
    shared_note: str | None = None


class HandOverRequestLine(BaseModel):
    model_config = ConfigDict(extra="allow")
    type: str = "hand_over_request"
    doc: str
    agent_id: str
    text: str
    id: str
    ts: str
    template_version: int | None = None
    shared_note: str | None = None


class HandOverAnswerLine(BaseModel):
    model_config = ConfigDict(extra="allow")
    type: str = "hand_over_answer"
    doc: str
    agent_id: str
    request_id: str
    id: str
    ts: str


# ---------------------------------------------------------------------------
# API request bodies. Fields that the original hand-rolled handlers validated
# themselves (non-empty after strip, etc.) stay Optional here on purpose --
# the manual checks in the route modules still do that work, so a
# missing/blank field keeps producing the same {"error": "..."} 400 body as
# before rather than FastAPI's generic 422. A genuinely wrong-typed field
# (e.g. a number where a string is expected) still 400s, just via
# app.py's _validation_error_handler instead.
# ---------------------------------------------------------------------------


class CreateDocRequest(BaseModel):
    title: str | None = None
    group: str | None = None
    language: str | None = None


class CreateGroupRequest(BaseModel):
    group: str | None = None


class ListenRequest(BaseModel):
    doc: str | None = None
    agent_id: str | None = None


class HeartbeatRequest(BaseModel):
    doc: str | None = None
    agent_id: str | None = None


class ListenGroupRequest(BaseModel):
    group: str | None = None
    agent_id: str | None = None


class ClearListenerRequest(BaseModel):
    doc: str | None = None
    agent_id: str | None = None


class ClearAwaitingRequest(BaseModel):
    """Body for POST /api/awaiting/clear (ADR 0033) -- browser-side,
    unlike `implementation_status` which only an agent ever writes."""

    doc: str | None = None
    section_id: str | None = None


class SetSectionResolvedRequest(BaseModel):
    doc: str | None = None
    section_id: str | None = None
    resolved: bool | None = None
    agent_id: str | None = None


class ArchiveDocRequest(BaseModel):
    doc: str | None = None
    archived: bool = True


class PostNoteRequest(BaseModel):
    """Body for POST /api/notes (ADR 0034) -- creates a new user note in a
    doc's own notes.json. `id`/`created_ts`/`updated_ts` are always
    server-generated, never caller-supplied, same convention as
    PostReplyRequest.
    """

    doc: str | None = None
    title: str | None = None
    body: str | None = None


class PutNoteRequest(BaseModel):
    """Body for PUT /api/notes/{note_id} (ADR 0034) -- edits an existing
    note. `title`/`body` are presence-sensitive, same convention as
    PostReplyRequest's `implementation_status`/`awaiting_user_input`
    (ADR 0028 Extension): a key the caller omits leaves that field
    unchanged; a key sent (even as an empty string) overwrites it.
    """

    doc: str | None = None
    title: str | None = None
    body: str | None = None


class PostCommentRequest(BaseModel):
    """Body for POST /api/comment.

    `extra="allow"` is load-bearing here, not cosmetic: the browser also
    carries `new_item_title` (legacy sub-thread, no longer sent), `new_section_title` (new top-level
    section), and/or `parent_comment_id` (which comment a legacy sub-thread was
    spawned from) on this same endpoint -- the whole body, known fields and
    these extras alike, gets appended to comments.jsonl verbatim, exactly as
    the original handler's plain dict-based approach did.
    """

    model_config = ConfigDict(extra="allow")
    doc: str | None = None
    section_id: str | None = None
    text: str | None = None


class PostReplyRequest(BaseModel):
    """Body for POST /api/reply (ADR 0028) -- the agent's own reply text,
    narrowly scoped to `replies`, `implementation_status`, and
    `awaiting_user_input` (no `html` field, unlike a direct file edit);
    `id`/`ts` are always server-generated, never caller-supplied.
    `agent_id` (ADR 0031) is optional and caller-supplied, same convention as
    ListenRequest -- without it, this call's metrics simply aren't recorded.

    `implementation_status`/`awaiting_user_input` are presence-sensitive, not
    value-sensitive: the route checks `"implementation_status" in
    body.model_fields_set` (and likewise for `awaiting_user_input`), not
    `body.implementation_status is not None`. A key the caller omits entirely
    leaves that field on the target untouched; a key sent explicitly as
    `null` (only meaningful for `awaiting_user_input`, which is itself
    nullable) clears it. This is what makes the endpoint backward compatible
    with pre-ADR-0033 callers that only ever send `{doc, section_id, text,
    agent_id}` -- they never set these keys, so `model_fields_set` never
    contains them, so these fields are never touched by their calls.

    `text` may be empty/omitted as long as at least one of
    `implementation_status`/`awaiting_user_input` is present (a status-only
    call with no reply appended) -- see routes_comments.py's `post_reply`.

    `comment_id`/`comment_state` (adr/0049) address one landed comment of
    the target: `comment_state` is "working" or "answered"; a `comment_id`
    with `text` and no `comment_state` means "answered".

    `kind` (adr/0047) is a plain optional passthrough string, not
    presence-sensitive like `implementation_status`/`awaiting_user_input`:
    there is no "clear kind" use case, only set-or-not-set. Omitted or
    `None` means an ordinary reply, same as before this field existed.

    `evidence` (adr/0055) is an optional list of EvidenceItem; an item with
    neither `url` nor `section_id` is rejected with 400. Omitted, `null` or
    empty means no evidence.
    """

    doc: str | None = None
    section_id: str | None = None
    text: str | None = None
    agent_id: str | None = None
    implementation_status: str | None = None
    awaiting_user_input: "AwaitingUserInput | None" = None
    kind: str | None = None
    evidence: list[EvidenceItem] | None = None
    comment_id: str | None = None
    comment_state: str | None = None


class PutSharedNoteRequest(BaseModel):
    """Body for PUT /api/shared-note (ADR 0036) -- the browser-edited,
    agent-must-read, never-notified doc-wide note. `text` may be an empty
    string (clearing the note), but the key must be present.
    """

    doc: str | None = None
    text: str | None = None


class ProposeSharedNoteRequest(BaseModel):
    """Body for POST /api/shared-note/propose (ADR 0041) -- the agent's own
    proposed replacement text for `shared_note`, reviewed by the user as a
    diff before it takes effect. Never writes `state.json`; instead a sidecar
    file (`shared_note_proposal.json`) is created/overwritten, last-proposal-
    wins, no queueing.
    """

    doc: str | None = None
    text: str | None = None


class EnsureSharedNoteSectionRequest(BaseModel):
    """Body for POST /api/shared-note/section (ADR 0036 extension) --
    browser-initiated, idempotent creation of the reserved `notatka-wspolna`
    section a doc's shared-note UI is anchored to. Unlike `/api/section`
    (ADR 0030, agent-initiated, arbitrary title/slug), this always creates
    the exact same reserved id/title and is a no-op if it already exists.
    """

    doc: str | None = None


class PostCommentLandRequest(BaseModel):
    """Body for POST /api/comment/land (ADR 0035) -- write 1 of ADR 0004's
    two-write protocol, moved off a direct `state.json` edit the same way
    ADR 0028 moved write 2. Looks up `comment_id` in `<doc>/comments.jsonl`
    (already posted via `POST /api/comment`) and appends that same
    `{id, text, ts}` to the target's `comments` array -- comments.jsonl
    itself is never modified by this call, only read.

    Landing the same `comment_id` twice is a no-op: if the target's
    `comments` array already has an entry with that `id`, the second call
    returns `{"ok": True, "id": comment_id}` without appending again or
    bumping `version` -- see routes_comments.py's `post_comment_land`.
    """

    doc: str | None = None
    section_id: str | None = None
    comment_id: str | None = None


class SetTagsRequest(BaseModel):
    doc: str | None = None
    section_id: str | None = None
    tags: list[str] | None = None
    id: Any = None


class SetActionRequest(BaseModel):
    scope: str | None = None
    id: str | None = None
    label: str | None = None
    text: str | None = None
    group: str | None = None
    doc: str | None = None


class PromoteActionRequest(BaseModel):
    id: str | None = None
    doc: str | None = None


class CommentLine(BaseModel):
    """One line of a doc's comments.jsonl (ADR 0006/0029): a comment, or a
    control-line variant (`tag_request`, `stop_listening`, `task_done`) that
    flows through the same append-only file. `extra="allow"` -- `id` is the
    only field every variant shares; everything else (`doc`, `section_id`,
    `text`, `type`, `ts`, and comment-only extras like `new_item_title`) is
    pass-through, same loose-validation discipline as `PostCommentRequest`.

    `shared_note` (ADR 0043) is a snapshot of the doc's `shared_note.text` at
    the moment this line was written, tagged onto every variant the same way
    `template_version` already is -- so an agent reacting to any notification
    (a `tail -F` line or a `GET /api/comments` catch-up entry) already has the
    doc's current standing note inline, without a separate `GET /api/state`
    call. Omitted when the doc has no `shared_note` set, same
    optional/omit-when-absent convention as `template_version`. Writing
    `shared_note` itself (`PUT /api/shared-note`) still never produces a line
    here (ADR 0036's invariant is unchanged) -- this field only ever rides
    along on a line that was going to be written anyway for some other
    reason.
    """

    model_config = ConfigDict(extra="allow")
    id: str
    shared_note: str | None = None


class PostSectionRequest(BaseModel):
    """Body for POST /api/section (ADR 0030) -- creates a new top-level
    section. `id` is always server-generated (slugified from `title`, deduped
    document-wide), never caller-supplied. `agent_id` (ADR 0031) is optional,
    same convention as PostReplyRequest.
    """

    doc: str | None = None
    title: str | None = None
    html: str | None = None
    agent_id: str | None = None


class PutSectionHtmlRequest(BaseModel):
    """ADR 0048."""

    doc: str | None = None
    section_id: str | None = None
    html: str | None = None
    agent_id: str | None = None


class PostItemRequest(BaseModel):
    """Body for POST /api/item (ADR 0030; agent-only, the browser no longer creates nested items) -- creates a new item nested under
    `parent_id` (any existing section/item id anywhere in the doc). `id` is
    always server-generated, same as PostSectionRequest. `agent_id` (ADR 0031)
    is optional, same convention as PostReplyRequest.
    """

    doc: str | None = None
    parent_id: str | None = None
    title: str | None = None
    html: str | None = None
    agent_id: str | None = None


class UnknownSinceIdError(BaseModel):
    """404 body for GET /api/comments when `since_id` isn't found in that
    doc's comments.jsonl (ADR 0029) -- surfaces the file's actual id range so
    the caller can tell a stale/wrong id apart from "nothing new" instead of
    silently getting everything back.
    """

    error: str = "unknown since_id"
    first_id: str | None = None
    last_id: str | None = None


class MetricsLine(BaseModel):
    """One line of an agent's `<DATA_DIR>/_agents/<agent_id>/metrics.jsonl`
    (ADR 0027): either a `metric` record or an `error` one, both tagged
    `doc`. `extra="allow"` -- `type` and `doc` are the only fields both
    variants share; everything else (`agent_id`, `ts`, `ack_latency_ms`,
    `final_latency_ms`, `tokens`, `compressed_since_last` for a metric;
    `source`, `reason` for an error) is pass-through, same loose-validation
    discipline as `CommentLine`. `agent_id` isn't written into an error
    record by the collector itself -- the caller fills it in from which
    agent's own file the line was read from before validating.
    """

    model_config = ConfigDict(extra="allow")
    type: str
    doc: str | None = None


class LatencyStats(BaseModel):
    """`latest`/`avg` over one agent's `ack_latency_ms` or
    `final_latency_ms` values for one doc (GET /api/metrics, ADR 0027) --
    `None` for both when that agent has no metric records for this doc yet.
    """

    latest: int | None = None
    avg: float | None = None


class AgentMetricsSummary(BaseModel):
    """One agent's per-doc metrics summary (GET /api/metrics). `latest` is
    the most recent `metric` record's own JSON (already includes its own
    `ts`/`tokens`/etc.), or `None` if this agent has only ever recorded
    errors for this doc. `errors` is every `error` record, unfiltered.
    """

    latest: dict[str, Any] | None = None
    metric_count: int = 0
    ack_latency_ms: LatencyStats = LatencyStats()
    final_latency_ms: LatencyStats = LatencyStats()
    total_tokens: int = 0
    errors: list[dict[str, Any]] = []


class MetricsAggregate(BaseModel):
    """Same shape as `AgentMetricsSummary`'s numeric fields, but summed/
    averaged across every agent reporting on this doc, for a single
    doc-level summary number."""

    metric_count: int = 0
    error_count: int = 0
    ack_latency_ms_avg: float | None = None
    final_latency_ms_avg: float | None = None
    total_tokens: int = 0


class MetricsSummary(BaseModel):
    """Body of GET /api/metrics?doc=<slug> (ADR 0027): per-agent summaries
    plus one doc-wide aggregate, built from every agent's own metrics.jsonl
    -- a UI widget can render this directly without extra client-side math
    beyond formatting.
    """

    doc: str
    agents: dict[str, AgentMetricsSummary] = {}
    aggregate: MetricsAggregate = MetricsAggregate()


class UnlandedComment(BaseModel):
    id: str
    section_id: str
    text: str
    ts: str | None = None


class HistoryMatch(BaseModel):
    kind: str
    section_id: str
    section_title: str | None = None
    index: int | None = None
    id: str | None = None
    snippet: str
    ts: str | None = None
    author: str | None = None


class HistorySearchResponse(BaseModel):
    doc: str
    q: str
    matches: list[HistoryMatch]


class HistoryVersionResponse(BaseModel):
    doc: str
    section_id: str
    index: int
    html: str
    ts: str | None = None
    author: str | None = None


class HistoryVersionSummary(BaseModel):
    index: int
    ts: str | None = None
    author: str | None = None


class HistoryListResponse(BaseModel):
    doc: str
    section_id: str
    max_entries: int
    versions: list[HistoryVersionSummary]


class HandOverStartRequest(BaseModel):
    doc: str | None = None
    agent_id: str | None = None


class HandOverAnswerRequest(BaseModel):
    doc: str | None = None
    hand_over_id: str | None = None
    agent_id: str | None = None
