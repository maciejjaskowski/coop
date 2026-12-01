"""/api/comment, /api/comment/land, /api/reply, /api/listen, /api/tags,
/api/section, /api/item, /api/shared-note, /api/shared-note/propose,
/api/shared-note/section, and /api/awaiting/clear routes (ADR 0025).

/api/comment/land (ADR 0035) is write 1 of ADR 0004's two-write protocol,
moved off a direct state.json edit the same way /api/reply (ADR 0028) moved
write 2: it looks up a comment already posted via /api/comment by id in
comments.jsonl (read-only -- never writes that file) and appends it to a
target's `comments` array, idempotently.

/api/shared-note (ADR 0036) is the structural inverse of notes.json
(ADR 0034): a browser-edited, doc-wide field the agent must always read
before replying to anything in that doc, but is never notified about when it
changes -- like /api/awaiting/clear, it writes state.json directly with no
corresponding comments.jsonl line. /api/shared-note/section (ADR 0036
extension) is a separate, idempotent, browser-initiated endpoint that
creates the reserved "notatka-wspolna" section the shared-note UI anchors
to -- not built on /api/section, since that endpoint's title-slugify path
can't reliably reproduce this exact reserved id.

/api/shared-note/propose (ADR 0041, extends ADR 0036) is a separate,
agent-initiated sibling of /api/shared-note: instead of overwriting
state.json directly, it writes a per-doc sidecar file
(shared_note_proposal.json, last-proposal-wins, no queueing) that GET
/api/state (routes_docs.py) surfaces as a derived `pending_shared_note_proposal`
field for the browser to diff against the current text. It never bumps
`version` and never writes comments.jsonl, same silent spirit as ADR 0036.
A successful PUT /api/shared-note always deletes this sidecar afterward
(every Save resolves any pending proposal, saved text or not).

/api/comment and /api/tags (ADR 0043) both tag the line they write with a
`shared_note` snapshot -- the doc's current `shared_note.text`, read fresh via
storage._shared_note_snapshot at write time, same "read live, don't cache"
shape as `template_version`. This lets an agent reacting to a notification
skip a separate GET /api/state call just to see the note. PUT /api/shared-note
itself still never writes a comments.jsonl line (ADR 0036 unchanged) -- the
snapshot only ever rides along on a line some other write already produces.

/api/tags queues a `tag_request` control line the same way a comment queues
one, per ADR 0017 -- closer to the comment flow than to doc listing.
/api/section and /api/item (ADR 0030) are agent-initiated state.json writes,
same family as /api/reply (ADR 0028). /api/reply also optionally sets
`implementation_status`/`awaiting_user_input` on the same target in the same
write (ADR 0028 extended, partially superseding ADR 0033's claim that these
have no dedicated endpoint for *setting* them). /api/awaiting/clear
(ADR 0033) is a browser-initiated state.json write -- same direct-write
shape as /api/reply, but the caller is the browser, not an agent, and it
only ever clears, never sets. May depend on models.py,
storage.py, and groups.py, but not on routes_docs.py or routes_actions.py.

/api/reply, /api/section, and /api/item each also call
storage._record_api_reply_metric after their write (ADR 0031): this records
a reply made through these endpoints synchronously, since
collect_metrics.py's transcript scan (ADR 0027) can never see one for
itself.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from interactive_docs import storage
from interactive_docs.models import (
    ClearAwaitingRequest,
    CommentEntry,
    DocTarget,
    EnsureSharedNoteSectionRequest,
    ListenRequest,
    PostCommentLandRequest,
    PostCommentRequest,
    PostItemRequest,
    PostReplyRequest,
    PostSectionRequest,
    ProposeSharedNoteRequest,
    PutSharedNoteRequest,
    ReplyEntry,
    SetTagsRequest,
    SharedNote,
    TagRequestLine,
    UnknownSinceIdError,
)

router = APIRouter()


@router.get("/api/comments")
def get_comments(doc: str, since_id: str | None = None):
    # ADR 0029: a stateless catch-up read of comments.jsonl -- the same file
    # `tail -F` already watches, just answerable without the watcher process
    # staying alive continuously. Deliberately reads only comments.jsonl, not
    # state.json: "what's in the file after this position" is exactly what a
    # live tail already answers, nothing more.
    if storage._load_doc_state(doc) is None:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    lines = storage._read_comments_lines(doc)
    if since_id is None:
        return lines
    ids = [line.get("id") for line in lines]
    if since_id not in ids:
        first_id = lines[0]["id"] if lines else None
        last_id = lines[-1]["id"] if lines else None
        return JSONResponse(
            status_code=404,
            content=UnknownSinceIdError(first_id=first_id, last_id=last_id).model_dump(),
        )
    return lines[ids.index(since_id) + 1 :]


@router.post("/api/comment")
def post_comment(body: PostCommentRequest):
    comment = body.model_dump(exclude_none=True)
    if "doc" not in comment or "section_id" not in comment or "text" not in comment:
        return JSONResponse(status_code=400, content={"error": "comment needs doc, section_id and text"})
    try:
        comments_file = storage._comments_file(comment["doc"])
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    comment.setdefault("id", uuid.uuid4().hex)
    comment.setdefault("ts", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    template_version = storage._template_version()
    if template_version is not None:
        comment.setdefault("template_version", template_version)
    shared_note = storage._shared_note_snapshot(comment["doc"])
    if shared_note is not None:
        comment.setdefault("shared_note", shared_note)
    with storage._write_lock, comments_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(comment) + "\n")
    return {"ok": True}


@router.post("/api/reply")
def post_reply(body: PostReplyRequest):
    # ADR 0028: the agent's own reply, write 2 of ADR 0004's two-write
    # protocol -- unlike /api/comment, this writes straight to state.json
    # (bump version, append to the target's own replies list), not to the
    # append-only comments.jsonl stream.
    #
    # ADR 0028 (extended) / partially supersedes ADR 0033: `implementation_status`
    # and `awaiting_user_input` may also be set here, in the same write/version
    # bump as the reply, instead of only via a separate direct state.json edit.
    # Presence, not value, decides whether a field is touched -- see
    # PostReplyRequest's docstring in models.py. `text` may be empty as long as
    # at least one of these two keys is present (a status-only call).
    doc = body.doc
    section_id = body.section_id
    text = body.text
    sets_status = "implementation_status" in body.model_fields_set
    sets_awaiting = "awaiting_user_input" in body.model_fields_set
    if not bool(doc) or not bool(section_id):
        return JSONResponse(status_code=400, content={"error": "reply needs doc and section_id"})
    if not bool(text) and not sets_status and not sets_awaiting:
        return JSONResponse(
            status_code=400,
            content={"error": "reply needs text, implementation_status, or awaiting_user_input"},
        )
    with storage._write_lock:
        state = storage._load_doc_state(doc)
        if state is None:
            return JSONResponse(status_code=404, content={"error": "unknown doc"})
        target = storage._find_target(state, section_id)
        if target is None:
            return JSONResponse(status_code=404, content={"error": "unknown section_id"})
        reply_id = None
        if bool(text):
            reply = ReplyEntry(
                id=uuid.uuid4().hex,
                text=text,
                ts=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                kind=body.kind,
            )
            target.replies.append(reply)
            reply_id = reply.id
        if sets_status:
            target.implementation_status = body.implementation_status
        if sets_awaiting:
            target.awaiting_user_input = body.awaiting_user_input
        state.version = (state.version or 0) + 1
        storage._write_doc_state(doc, state)
    storage._record_api_reply_metric(doc, state, body.agent_id)
    return {"ok": True, "id": reply_id}


@router.post("/api/comment/land")
def post_comment_land(body: PostCommentLandRequest):
    # ADR 0035: write 1 of ADR 0004's two-write protocol, moved off a direct
    # state.json edit the same way ADR 0028 moved write 2. Looks up
    # comment_id in comments.jsonl (read-only -- that file is never written
    # here) and appends the same {id, text, ts} to the target's own
    # `comments` array. Idempotent: landing the same comment_id twice is a
    # no-op, no second append, no second version bump.
    doc = body.doc
    section_id = body.section_id
    comment_id = body.comment_id
    if not bool(doc) or not bool(section_id) or not bool(comment_id):
        return JSONResponse(
            status_code=400, content={"error": "comment/land needs doc, section_id and comment_id"}
        )
    with storage._write_lock:
        state = storage._load_doc_state(doc)
        if state is None:
            return JSONResponse(status_code=404, content={"error": "unknown doc"})
        target = storage._find_target(state, section_id)
        if target is None:
            return JSONResponse(status_code=404, content={"error": "unknown section_id"})
        lines = storage._read_comments_lines(doc)
        line = next((line for line in lines if line.get("id") == comment_id), None)
        if line is None:
            return JSONResponse(status_code=404, content={"error": "unknown comment_id"})
        if any(comment.id == comment_id for comment in target.comments):
            return {"ok": True, "id": comment_id}
        target.comments.append(
            CommentEntry(id=line["id"], text=line["text"], ts=line.get("ts"))
        )
        state.version = (state.version or 0) + 1
        storage._write_doc_state(doc, state)
    return {"ok": True, "id": comment_id}


@router.put("/api/shared-note")
def put_shared_note(body: PutSharedNoteRequest):
    # ADR 0036: the structural inverse of notes.json (ADR 0034) -- the agent
    # must always read this field, but is never notified when it changes.
    # Deliberately never writes a comments.jsonl line (no tail -F event, no
    # GET /api/comments catch-up entry); version IS bumped so the browser's
    # own GET /api/state poll picks up the saved text, but that's the only
    # signal, and the agent has no mechanism that watches version alone.
    doc = body.doc
    text = body.text
    if not bool(doc):
        return JSONResponse(status_code=400, content={"error": "shared-note needs doc"})
    with storage._write_lock:
        state = storage._load_doc_state(doc)
        if state is None:
            return JSONResponse(status_code=404, content={"error": "unknown doc"})
        state.shared_note = SharedNote(
            text=text or "", updated_ts=datetime.now(timezone.utc).isoformat(timespec="seconds")
        )
        state.version = (state.version or 0) + 1
        storage._write_doc_state(doc, state)
        # ADR 0041: every Save resolves whatever propose/* sidecar was
        # pending, whether or not the saved text matches it verbatim -- the
        # user may have edited the proposed text before saving. Deleting a
        # nonexistent sidecar is a silent no-op (Path.unlink(missing_ok=True)).
        storage._delete_shared_note_proposal(doc)
    return {"ok": True}


@router.post("/api/shared-note/propose")
def propose_shared_note(body: ProposeSharedNoteRequest):
    # ADR 0041: the agent's proposed replacement text for shared_note,
    # reviewed by the user as a diff before it takes effect -- unlike PUT
    # /api/shared-note above, this never touches state.json (no version
    # bump, no comments.jsonl line, ADR 0036's "silent" spirit preserved).
    # Instead it writes a sidecar file the browser discovers visually via its
    # own GET /api/state poll. Last-proposal-wins: a second propose call
    # simply overwrites the sidecar, no queueing/locking.
    doc = body.doc
    text = body.text
    if not bool(doc):
        return JSONResponse(status_code=400, content={"error": "shared-note/propose needs doc"})
    with storage._write_lock:
        state = storage._load_doc_state(doc)
        if state is None:
            return JSONResponse(status_code=404, content={"error": "unknown doc"})
        storage._write_shared_note_proposal(
            doc, text or "", datetime.now(timezone.utc).isoformat(timespec="seconds")
        )
    return {"ok": True}


@router.post("/api/shared-note/section")
def ensure_shared_note_section(body: EnsureSharedNoteSectionRequest):
    # ADR 0036 extension: browser-initiated, idempotent creation of the
    # reserved section the shared-note UI is anchored to -- a backfill path
    # for docs created before every new doc got this section by default (see
    # routes_docs.py's create_doc). Deliberately not built on /api/section
    # (ADR 0030) -- that endpoint is agent-initiated and slugifies an
    # arbitrary title, which would never reliably produce this exact reserved
    # id (storage._slugify("Notatka wspólna") does not round-trip to
    # "notatka-wspolna"). No agent_id/metrics recording here; this isn't an
    # agent action. Id/title are storage.SHARED_NOTE_SECTION_ID/_TITLE, the
    # single source of truth create_doc also uses -- this module may not
    # depend on routes_docs.py, so the constants live in storage.py instead.
    doc = body.doc
    if not bool(doc):
        return JSONResponse(status_code=400, content={"error": "shared-note/section needs doc"})
    with storage._write_lock:
        state = storage._load_doc_state(doc)
        if state is None:
            return JSONResponse(status_code=404, content={"error": "unknown doc"})
        if storage._find_target(state, storage.SHARED_NOTE_SECTION_ID) is not None:
            return {"ok": True}
        state.sections.append(
            DocTarget(
                id=storage.SHARED_NOTE_SECTION_ID,
                title=storage.SHARED_NOTE_SECTION_TITLE,
                html="",
            )
        )
        state.version = (state.version or 0) + 1
        storage._write_doc_state(doc, state)
    return {"ok": True}


@router.post("/api/section")
def post_section(body: PostSectionRequest):
    # ADR 0030: agent-initiated section creation -- the agent no longer
    # slugifies/dedupes/appends by hand (SKILL.md's "new top-level section"
    # procedure), the server does it, same as /api/reply moved reply-writing
    # off the agent.
    doc = body.doc
    title = body.title
    if not bool(doc) or not bool(title):
        return JSONResponse(status_code=400, content={"error": "section needs doc and title"})
    base_slug = storage._slugify(title)
    if not base_slug:
        return JSONResponse(status_code=400, content={"error": "title produced an empty slug"})
    with storage._write_lock:
        state = storage._load_doc_state(doc)
        if state is None:
            return JSONResponse(status_code=404, content={"error": "unknown doc"})
        node_id = storage._unique_slug(base_slug, storage._collect_all_ids(state))
        state.sections.append(DocTarget(id=node_id, title=title, html=body.html or ""))
        state.version = (state.version or 0) + 1
        storage._write_doc_state(doc, state)
    storage._record_api_reply_metric(doc, state, body.agent_id)
    return {"ok": True, "id": node_id}


@router.post("/api/item")
def post_item(body: PostItemRequest):
    # ADR 0030: agent-initiated item creation, nested under any existing
    # section/item id anywhere in the doc (found via the same recursive walk
    # _find_target already does for /api/reply's section_id).
    doc = body.doc
    parent_id = body.parent_id
    title = body.title
    if not bool(doc) or not bool(parent_id) or not bool(title):
        return JSONResponse(
            status_code=400, content={"error": "item needs doc, parent_id and title"}
        )
    base_slug = storage._slugify(title)
    if not base_slug:
        return JSONResponse(status_code=400, content={"error": "title produced an empty slug"})
    with storage._write_lock:
        state = storage._load_doc_state(doc)
        if state is None:
            return JSONResponse(status_code=404, content={"error": "unknown doc"})
        parent = storage._find_target(state, parent_id)
        if parent is None:
            return JSONResponse(status_code=404, content={"error": "unknown parent_id"})
        node_id = storage._unique_slug(base_slug, storage._collect_all_ids(state))
        if parent.items is None:
            parent.items = []
        parent.items.append(DocTarget(id=node_id, title=title, html=body.html or ""))
        state.version = (state.version or 0) + 1
        storage._write_doc_state(doc, state)
    storage._record_api_reply_metric(doc, state, body.agent_id)
    return {"ok": True, "id": node_id}


@router.post("/api/awaiting/clear")
def clear_awaiting(body: ClearAwaitingRequest):
    # ADR 0033: unlike `implementation_status`, `awaiting_user_input` is
    # clearable straight from the browser, no agent round trip -- the whole
    # point is to let the user turn the "waiting on you" signal off the
    # moment they've acted on it, not wait for an agent to pick a queued
    # request back up (see routes_comments.py's own /api/tags doc comment
    # for why that detour exists for *agent-interpreted* requests; clearing
    # a bool is purely mechanical and needs no agent judgment).
    doc = body.doc
    section_id = body.section_id
    if not bool(doc) or not bool(section_id):
        return JSONResponse(status_code=400, content={"error": "awaiting/clear needs doc and section_id"})
    with storage._write_lock:
        state = storage._load_doc_state(doc)
        if state is None:
            return JSONResponse(status_code=404, content={"error": "unknown doc"})
        target = storage._find_target(state, section_id)
        if target is None:
            return JSONResponse(status_code=404, content={"error": "unknown section_id"})
        target.awaiting_user_input = None
        state.version = (state.version or 0) + 1
        storage._write_doc_state(doc, state)
    return {"ok": True}


@router.post("/api/listen")
def listen(body: ListenRequest):
    doc = body.doc
    agent_id = body.agent_id
    if not bool(doc) or not bool(agent_id):
        return JSONResponse(status_code=400, content={"error": "listen needs doc and agent_id"})
    try:
        listeners_file = storage._listeners_file(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    with storage._write_lock:
        listeners = storage._read_listeners(doc)
        if not any(entry.get("agent_id") == agent_id for entry in listeners):
            listeners.append(
                {
                    "agent_id": agent_id,
                    "registered_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                }
            )
            listeners_file.write_text(json.dumps(listeners, indent=2), encoding="utf-8")
    return {"ok": True}


@router.post("/api/tags")
def set_tags(body: SetTagsRequest):
    # User-settable status stickers, from the browser -- but this never
    # touches state.json itself (no read, no write, no version bump).
    # Like a comment, it's only a *request*: it appends a "tag_request"
    # control line to comments.jsonl (same append mechanism as
    # "stop_listening"), and a watching Claude Code session is the only
    # one that ever applies it to state.json.
    doc = body.doc
    section_id = body.section_id
    tags = body.tags
    if doc is None or not doc or section_id is None or not section_id or not isinstance(tags, list):
        return JSONResponse(status_code=400, content={"error": "tags needs doc, section_id and a tags list"})
    tags = [str(t).strip() for t in tags if str(t).strip()]
    try:
        comments_file = storage._comments_file(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    control_line = TagRequestLine(
        doc=doc,
        section_id=section_id,
        tags=tags,
        id=body.id or uuid.uuid4().hex,
        ts=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        template_version=storage._template_version(),
        shared_note=storage._shared_note_snapshot(doc),
    )
    with storage._write_lock, comments_file.open("a", encoding="utf-8") as f:
        f.write(control_line.model_dump_json(exclude_none=True) + "\n")
    return {"ok": True, "id": control_line.id}
