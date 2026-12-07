"""The push-daemon polling loop driving a `Bridge` from the hub's existing
HTTP API (ADR 0044). Each doc's own catch-up cursor (`since_id`) is
persisted to a small local checkpoint file (`_CursorStore`, ADR 0044
amendment) as it advances, and reloaded from there -- instead of always
starting at `None` -- the next time that doc is watched, including after
this process itself has been killed and restarted. This is this bridge's
own private "how far did I get" bookkeeping; it is not a second copy of the
hub's own comment history, which remains the sole durable record (ADR
0029) -- losing the checkpoint file (or a stale/unknown entry in it) is
recovered the same way an unknown in-memory cursor always was: fall back to
`since_id=None` and let the hub's own catch-up replay whatever is actually
new. A restart does still lose this process's own in-memory pause
bookkeeping and any running `pi` subprocess -- a comment already landed
*and* replied before the restart is never redone (landing is idempotent,
ADR 0035; re-feeding/re-replying is avoided by the persisted cursor
above), but one that was landed yet not fed/replied before a crash is
reprocessed as if new on the next poll. Accepted, documented gap, not a
silent loss: it's always visible again via `GET /api/comments`.

Which groups get watched is itself discovered, not configured: every main
thread cycle (`run_forever` -> `poll_once`) re-polls `GET /api/groups`
(`refresh_watched_groups`) and starts watching (`watch_group`) any group not
already watched that currently matches the configured filter -- either "name
starts with the `pi-` prefix" or "every group, unfiltered" depending on
`require_marker`. A group already being watched is never re-registered
(`_watched_groups` dedup), and a group that stops matching is never
un-watched -- only an explicit `stop_listening` control line drops any
watch in this daemon, at either the doc or group level.

Each doc, once discovered, gets its own dedicated worker thread
(`watch_doc` starts it, lazily, the first time that doc is seen) that owns
that doc's entire poll/land/feed/reply loop end to end, independent of every
other doc's thread and of the main thread's own discovery loop. This is
what makes one doc's slow `pi` reply (a real production case blocked for
~10 minutes) no longer stall every other watched doc: the main thread only
ever does discovery (`poll_once` -> `refresh_watched_groups` ->
`watch_group`/`watch_doc`), never a doc's own comment polling or `Bridge`
call, so it is never the one blocked waiting on a slow `pi` reply. No new
in-memory queue exists between discovery and a doc's worker thread, and none
is needed: `GET /api/comments`'s own `since_id` cursor (backed by
`comments.jsonl`, ADR 0029) already is the durable, ordered, per-doc queue a
thread starting fresh (or recovering from `UnknownSinceId`) replays from --
duplicating that as an in-process queue would just be a second, redundant,
non-durable copy of the same ordering guarantee. A doc's thread, once
started, is never stopped by discovery -- only that doc's own
`stop_listening` control line (read by that doc's own thread, since it's the
one polling that doc's comments) ends it, by returning from the thread's
loop.

Per-doc handling of one notification line, in order (now run inside that
doc's own worker thread rather than inline in a shared loop, but otherwise
unchanged):

1. `stop_listening` whose `agent_id` matches ours: drop the watch for that
   doc. (We never register for a group's own `events.jsonl` stream --
   see `watch_group`'s docstring for why new docs are picked up by polling
   `GET /api/docs?group=` instead.)
2. `hand_over_request` whose `agent_id` matches ours (ADR 0056): the bridge
   asks pi for the updated shared note, proposes it through
   `POST /api/shared-note/propose` and answers through
   `POST /api/hand-over/answer`. When pi is paused or crashes, returns an
   empty note, or the hub refuses the proposal, the bridge posts a reply in
   General that says why and still answers, so the page shows the hand-over
   as done with no proposal instead of timing out. When the bridge cannot
   read the hub state to check the request, it answers without confirming
   the request is still open; the hub refuses the answer unless the
   hand-over is pending, and only an accepted answer is followed by the
   General reply naming the reason, so a replayed done or timed-out request
   draws neither. If the hub is unreachable for the answer too, nothing is
   posted. A request for another agent is ignored.
3. Anything else lacking a `text`/`section_id` (e.g. `tag_request`): no
   opinion, skipped -- unlike the SKILL.md agent loop, this bridge never
   applies tags or makes any edit/discuss judgment call.
4. A comment carrying `new_section_title` (browser-created section, its
   `section_id` is the `__doc__` placeholder) or `new_item_title` (legacy
   sub-thread under `section_id`): the section/item is first created through
   `POST /api/section` / `POST /api/item` with our `agent_id`, and the
   returned id replaces `section_id` for everything below -- landing, the
   `pi` prompt and every reply. If that creation fails the line is logged
   and skipped, like a failed land.
5. A normal comment: always landed first (`POST /api/comment/land`), so it
   stays visible in the doc's own state regardless of what happens next.
   Then, unless this doc's bridge is currently paused:
   - if paused and the comment's text contains "restart" (case-insensitive):
     treated as an instruction *to the bridge*, not content for pi --
     `Bridge.restart()` is called, the doc is unpaused, and a confirmation
     reply is posted. This was the simplest of the trigger options raised
     in the grill-me session (`first-blood` doc, Q8/Q9); it needs no new
     hub-side state and no out-of-band signal, just a comment like any
     other.
   - if paused and the text doesn't mention "restart": the comment stays
     landed (visible) but is not fed to pi and draws no further reply --
     avoids re-raising the crash flag on every single comment made while
     paused.
   - otherwise: fed to `Bridge.send()`. A comment that starts with `/` (a pi
     slash command) is always verbatim and the block waits for the next
     normal comment. Other comments are verbatim unless the doc's active agent
     instructions (ADR 0056, `GET /api/agent-instructions`) differ from what
     this doc's pi process was last given: then a block with the active text
     and its hooks is put before the comment text. A `BridgeCrashed` pauses
     the doc and posts the crash-flag reply; a normal reply posts pi's own
     response text back, verbatim, via `POST /api/reply`. When pi already
     posted its answer through `POST /api/reply` itself during the turn
     (`BridgeReply.posted_own_reply`), the bridge does not post the final text
     -- that would show the same answer twice -- but it still posts the
     thinking (adr/0047) as a `kind="thinking"` reply, before pi's own reply
     (the bridge hands it over through `post_thinking` when pi's reply call
     is complete, before pi runs it), and marks the comment `answered`. Pi
     sends the `comment_id` it was given in its own `POST /api/reply`, which
     links its reply to the comment.

Crash isolation is now at thread granularity rather than the shared-loop
`try`/`except` it used to be: a `hub.land()` failure or a `BridgeCrashed`
still never escapes the doc that raised it (see `_handle_line` below), and
an unhandled error of any other kind inside a doc's worker loop is also
caught there and logged, so one doc's own thread outliving a bug never
takes any other doc's thread -- or the main discovery thread -- down with
it.

The main (discovery) thread gets the same treatment, one level up:
`poll_once` catches any unhandled error from `refresh_watched_groups` (e.g.
a transient hub outage surfacing as an httpx connection error from
`list_groups`/`list_docs`/`listen_group`) and logs it rather than letting
it propagate out of `run_forever`'s loop. This matters beyond discovery
itself staying up: every doc's worker thread is started with `daemon=True`
(see `watch_doc`), so this process dying would take every one of those
threads down with it too, even ones with nothing to do with the hub
outage -- a transient hub outage must cost the discovery loop one skipped
cycle, not the whole bridge process.
"""
from __future__ import annotations

import functools
import json
import logging
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, cast

from bridges.base import Bridge, BridgeCrashed
from bridges.config import DEFAULT_HEARTBEAT_INTERVAL_SECONDS, LOGGER_NAME
from bridges.hub_client import STATE_ROUTE, HubClient, UnknownSinceId

logger = logging.getLogger(LOGGER_NAME)

RESTART_KEYWORD = "restart"
NEW_SECTION_TITLE_FIELD = "new_section_title"
NEW_ITEM_TITLE_FIELD = "new_item_title"
FALLBACK_SECTION_ID = "general"
HUB_ERROR_FIELD = "error"

CRASH_REPLY = (
    "pi-rpc bridge: the Pi process for this doc crashed and has been "
    "paused -- say 'restart' to resume."
)
SECTION_NOT_CREATED_REPLY = (
    "pi-rpc bridge: the section \"{title}\" was not created ({reason}). "
    "Your comment is kept here in General."
)
RESTART_REPLY = "pi-rpc bridge: restarted the Pi process for this doc."

HAND_OVER_REQUEST_TYPE = "hand_over_request"

HAND_OVER_PROMPT_TEMPLATE = (
    "The owner hands this thread over to a fresh agent (hand-over {hand_over_id}). Read the shared note "
    "(GET {state_route}?doc={doc}) and the thread, then write the updated shared note for the fresh agent. "
    "Do not post it and do not call POST /api/reply. Your closing text must be only the full text of the "
    "updated shared note."
)
HAND_OVER_FAILED_REPLY = (
    "pi-rpc bridge: the hand-over could not produce a shared note ({reason}). "
    "No note was proposed: skip the proposal and stop this agent."
)
HAND_OVER_PENDING_STATUS = "pending"
HAND_OVER_EMPTY_NOTE_REASON = "the agent returned an empty note"
HAND_OVER_POSTED_OWN_REPLY_REASON = "the agent posted its own reply instead of returning the note"
HAND_OVER_STATE_READ_REASON = "the bridge could not read the hub state to check the request"
HAND_OVER_PAUSED_REASON = "the Pi process for this doc is paused"

DEFAULT_POLL_INTERVAL_SECONDS = 1.5

INSTRUCTIONS_BLOCK_TEMPLATE = "<agent_instructions>\n{body}\n</agent_instructions>\n"
INSTRUCTIONS_HOOK_TEMPLATE = '<hook event="{event}">{text}</hook>'
INSTRUCTIONS_CLEARED_BODY = "The owner removed the extra agent instructions. Follow only the base instructions."


class _CursorStore:
    """Persists every watched doc's catch-up cursor (`since_id`) to a single
    flat JSON file (`{doc_slug: since_id}`), so a daemon restart can reload
    each doc's own progress instead of starting over at `since_id=None`
    (ADR 0044 amendment). Deliberately one file for every doc, not one file
    per doc -- same "one process, one checkpoint" simplicity as the rest of
    this daemon's own deployment story.

    Read once per doc, by `watch_doc` (today, always the main discovery
    thread); written repeatedly thereafter, once per poll cycle, by that
    doc's own worker thread. Those writes come from as many different
    threads as there are watched docs, all against the same shared file, so
    a lock serializes every read-modify-write here -- the same discipline
    `PiBridgeDaemon._lock` already applies to `self._docs` for the same
    reason. `path=None` disables persistence entirely (an explicit opt-out,
    see `BridgeConfig.cursor_file_path`), reverting to the pre-amendment
    in-memory-only behavior.
    """

    def __init__(self, path: Path | None):
        self._path = path
        self._lock = threading.Lock()

    def load(self, doc: str) -> str | None:
        if self._path is None:
            return None
        with self._lock:
            return self._read().get(doc)

    def save(self, doc: str, since_id: str | None) -> None:
        if self._path is None:
            return
        with self._lock:
            data = self._read()
            data[doc] = since_id
            self._write(data)

    def _read(self) -> dict[str, str | None]:
        assert self._path is not None
        try:
            raw = self._path.read_text()
        except FileNotFoundError:
            return {}
        try:
            return cast("dict[str, str | None]", json.loads(raw))
        except json.JSONDecodeError:
            logger.warning("cursor file %s is corrupt, treating as empty", self._path)
            return {}

    def _write(self, data: dict[str, str | None]) -> None:
        assert self._path is not None
        # Write to a sibling tmp file and rename over the real one so a
        # crash mid-write never leaves a half-written, corrupt checkpoint
        # behind -- a crash costs at most the in-flight cycle's own update,
        # same granularity as the in-memory cursor it backs up.
        self._path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self._path.with_suffix(self._path.suffix + ".tmp")
        tmp_path.write_text(json.dumps(data))
        tmp_path.replace(self._path)


@dataclass
class _DocState:
    since_id: str | None = None
    paused: bool = False
    # Per-doc stop signal: set either by that doc's own worker thread (on a
    # stop_listening line addressed to us) or by stop_all() during shutdown.
    # Never touched by any *other* doc's thread.
    stop_event: threading.Event = field(default_factory=threading.Event)
    thread: threading.Thread | None = None
    instructions_signature_sent: str | None = None


class PiBridgeDaemon:
    def __init__(
        self,
        hub: HubClient,
        bridge: Bridge,
        agent_id: str,
        poll_interval_seconds: float = DEFAULT_POLL_INTERVAL_SECONDS,
        cursor_path: Path | None = None,
        heartbeat_interval_seconds: float = DEFAULT_HEARTBEAT_INTERVAL_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ):
        self._hub = hub
        self._heartbeat_interval_seconds = heartbeat_interval_seconds
        self._clock = clock
        self._last_heartbeat_at: float | None = None
        self._bridge = bridge
        self._agent_id = agent_id
        self._poll_interval_seconds = poll_interval_seconds
        # cursor_path=None (the default): no persisted cursor, same
        # in-memory-only behavior every test and caller that doesn't pass
        # one already relies on; production passes
        # BridgeConfig.cursor_file_path (see scripts/pi_bridge.py).
        self._cursor_store = _CursorStore(cursor_path)
        self._docs: dict[str, _DocState] = {}
        self._watched_groups: set[str] = set()
        # Guards self._docs: the main thread reads/writes it from watch_doc
        # (discovery) while any doc's own worker thread may concurrently pop
        # its own entry out of it (stop_listening, in _handle_line). A plain
        # dict's individual ops are atomic under the GIL, but the
        # check-then-insert in watch_doc and the discovery loop's use of this
        # dict are not, hence the lock. self._watched_groups is only ever
        # touched by the main thread (discovery), so it needs no lock.
        self._lock = threading.Lock()

    def watch_doc(self, doc: str) -> None:
        with self._lock:
            if doc in self._docs:
                return
        self._hub.listen(doc, self._agent_id)
        # Resume from this doc's own persisted cursor (ADR 0044 amendment)
        # rather than always starting at since_id=None -- the whole point of
        # _CursorStore. A doc watched for the first time ever (nothing
        # persisted yet) or with persistence disabled (cursor_path=None)
        # both load() to None here, same as the pre-amendment default.
        doc_state = _DocState(since_id=self._cursor_store.load(doc))
        with self._lock:
            self._docs[doc] = doc_state
        thread = threading.Thread(
            target=self._run_doc_worker,
            args=(doc, doc_state),
            name=f"pi-bridge-doc:{doc}",
            daemon=True,
        )
        doc_state.thread = thread
        thread.start()

    def watch_group(self, group: str) -> None:
        # Registers as a group listener (so a human watching listeners.json
        # can see this bridge is active) and picks up every doc currently in
        # the group. New docs joining later are picked up by re-polling
        # GET /api/docs?group= every discovery cycle instead of tailing
        # the group's own events.jsonl -- the latter would mean reading a
        # file under INTERACTIVE_DOCS_DATA directly, which this bridge
        # deliberately never does (HTTP API only, per the grill-me session's
        # Q6 answer).
        if group in self._watched_groups:
            self._refresh_group_docs(group)
            return
        self._hub.listen_group(group, self._agent_id)
        self._watched_groups.add(group)
        self._refresh_group_docs(group)

    def _refresh_group_docs(self, group: str) -> None:
        for entry in self._hub.list_docs(group=group):
            self.watch_doc(entry["slug"])

    def refresh_watched_groups(self, require_marker: bool) -> None:
        # The discovery layer above watch_group: re-polls GET /api/groups
        # every cycle and starts watching any group not already watched that
        # currently matches, the same "poll and pick up what's new, never
        # un-watch on a passing condition" discipline watch_group's own doc
        # discovery already applies one level down. A group that stops
        # matching (e.g. a marker renamed away) is never un-watched here --
        # only an explicit stop_listening control line drops a watch
        # anywhere in this daemon, same as _handle_line's doc-level handling.
        for group in self._hub.list_groups():
            if require_marker and not group.startswith("pi-"):
                continue
            self.watch_group(group)

    def _send_heartbeats_when_due(self) -> None:
        now = self._clock()
        if (
            self._last_heartbeat_at is not None
            and now - self._last_heartbeat_at < self._heartbeat_interval_seconds
        ):
            return
        self._last_heartbeat_at = now
        with self._lock:
            docs = list(self._docs)
        for doc in docs:
            try:
                self._hub.heartbeat(doc, self._agent_id)
            except Exception:
                logger.exception("doc %s: heartbeat failed, will retry next interval", doc)

    def poll_once(self, require_marker: bool = True) -> None:
        # Main-thread side of the loop: discovery only. A doc's own comment
        # catch-up/land/feed/reply handling runs continuously on that doc's
        # own worker thread (started by watch_doc, looping in
        # _run_doc_worker below) -- it is no longer driven from here, so
        # that one doc's slow `pi` reply can never delay this method, or any
        # other doc's thread, from running.
        #
        # An unhandled exception here (e.g. an httpx connection error from
        # the hub being transiently unreachable, a real production case) is
        # caught and logged rather than left to propagate out of
        # run_forever's loop: every doc's worker thread is daemon=True, so
        # this process dying would silently kill every one of them too, not
        # just stall discovery for a cycle. Same isolation discipline as
        # _run_doc_worker's own per-doc try/except below, just at the main
        # thread's discovery granularity instead.
        self._send_heartbeats_when_due()
        try:
            self.refresh_watched_groups(require_marker)
        except Exception:
            logger.exception(
                "discovery: unhandled error refreshing watched groups, will retry next cycle"
            )

    def _run_doc_worker(self, doc: str, doc_state: _DocState) -> None:
        # One doc's entire poll/land/feed/reply loop, isolated in its own
        # thread: an unhandled exception here is caught and logged so it
        # never propagates to any other doc's thread or to the main
        # (discovery) thread -- the same crash-isolation discipline the
        # single shared loop used to provide via poll_once's per-doc
        # try/except, now at thread granularity instead.
        while not doc_state.stop_event.is_set():
            try:
                keep_going = self._poll_doc(doc, doc_state)
            except Exception:
                logger.exception(
                    "doc %s: unhandled error in worker thread poll cycle, will retry next cycle",
                    doc,
                )
                keep_going = True
            if not keep_going:
                return
            doc_state.stop_event.wait(self._poll_interval_seconds)

    def _poll_doc(self, doc: str, doc_state: _DocState) -> bool:
        """Runs one catch-up+handle cycle for `doc`. Returns False once this
        doc's watch has been dropped (a stop_listening line addressed to us
        was among the lines just handled), signalling the caller to stop
        looping; True otherwise."""
        try:
            lines = self._hub.poll_comments(doc, since_id=doc_state.since_id)
        except UnknownSinceId:
            # Covers both a stale in-memory cursor and a stale *persisted*
            # one just reloaded by watch_doc (e.g. this doc's comments.jsonl
            # was reset hub-side) -- same recovery either way: drop back to
            # since_id=None and let the loop below's per-line save()
            # overwrite the stale persisted entry once new lines arrive.
            logger.warning("doc %s: stale since_id, catching up from scratch", doc)
            doc_state.since_id = None
            self._cursor_store.save(doc, None)
            lines = self._hub.poll_comments(doc, since_id=None)

        keep_going = True
        for line in lines:
            if not self._handle_line(doc, doc_state, line):
                keep_going = False
            doc_state.since_id = line["id"]
            # Persisted after each line (ADR 0044 amendment), not just once
            # per poll cycle, so a restart mid-cycle loses at most the
            # in-flight line, matching the in-memory cursor's own
            # per-line granularity.
            self._cursor_store.save(doc, doc_state.since_id)
        return keep_going

    def _instructions_prefix(self, doc: str, doc_state: _DocState) -> tuple[str, str | None]:
        try:
            active = self._hub.agent_instructions(doc)
        except Exception as e:
            logger.error("doc %s: reading agent instructions failed: %s", doc, e)
            return "", None
        signature = json.dumps(active, sort_keys=True) if active is not None else None
        if signature == doc_state.instructions_signature_sent:
            return "", None
        if active is None:
            return INSTRUCTIONS_BLOCK_TEMPLATE.format(body=INSTRUCTIONS_CLEARED_BODY), signature
        hooks = [
            INSTRUCTIONS_HOOK_TEMPLATE.format(event=event, text=hook_text)
            for event, hook_text in (active.get("hooks") or {}).items()
        ]
        block = INSTRUCTIONS_BLOCK_TEMPLATE.format(body="\n".join([str(active.get("text", "")), *hooks]))
        return block, signature

    def _post_thinking(self, doc: str, section_id: str, thinking: str) -> None:
        self._hub.reply(doc, section_id, thinking, self._agent_id, kind="thinking")

    def _handle_line(self, doc: str, doc_state: _DocState, line: dict[str, Any]) -> bool:
        """Returns False if this line was a stop_listening addressed to us
        (the doc's watch has been dropped); True otherwise."""
        if line.get("type") == "stop_listening":
            if line.get("agent_id") == self._agent_id:
                logger.info("doc %s: stop_listening for %s, dropping watch", doc, self._agent_id)
                with self._lock:
                    self._docs.pop(doc, None)
                doc_state.stop_event.set()
                return False
            return True

        if line.get("type") == HAND_OVER_REQUEST_TYPE:
            if line.get("agent_id") == self._agent_id:
                self._handle_hand_over(doc, doc_state, line)
            return True

        if "text" not in line or not line.get("section_id"):
            return True  # a control line this bridge has no opinion on (tag_request, task_done, ...)

        text = line["text"] or ""
        comment_id = line["id"]

        try:
            section_id = self._resolve_section_id(doc, line)
        except Exception as e:
            logger.error("doc %s: section creation failed for comment %s: %s", doc, comment_id, e)
            self._report_failed_creation(doc, line, e)
            return True

        try:
            self._hub.land(doc, section_id, comment_id)
        except Exception as e:
            # A hub-API failure here (e.g. httpx.HTTPStatusError from a 404
            # on POST /api/comment/land) must stay scoped to this one doc's
            # line, same isolation discipline as BridgeCrashed below -- it
            # must never propagate out of _poll_doc/_run_doc_worker and take
            # down this doc's own thread, let alone any other doc's.
            logger.error("doc %s: comment/land failed for comment %s: %s", doc, comment_id, e)
            return True

        if doc_state.paused:
            if RESTART_KEYWORD in text.lower():
                self._bridge.restart(doc)
                doc_state.paused = False
                doc_state.instructions_signature_sent = None
                self._hub.reply(doc, section_id, RESTART_REPLY, self._agent_id)
            return True

        try:
            self._hub.reply(doc, section_id, "", self._agent_id, comment_id=comment_id, comment_state="working")
        except Exception as e:
            logger.error("doc %s: working state failed for comment %s: %s", doc, comment_id, e)

        prefix, signature = ("", None) if text.startswith("/") else self._instructions_prefix(doc, doc_state)
        try:
            reply = self._bridge.send(
                doc,
                prefix + text,
                section_id,
                comment_id,
                post_thinking=functools.partial(self._post_thinking, doc, section_id),
            )
        except BridgeCrashed as e:
            doc_state.paused = True
            doc_state.instructions_signature_sent = None
            logger.error("doc %s: pi process crashed: %s", doc, e)
            self._hub.reply(doc, section_id, CRASH_REPLY, self._agent_id)
            return True

        if prefix:
            doc_state.instructions_signature_sent = signature

        if reply.posted_own_reply:
            if reply.thinking:
                self._hub.reply(doc, section_id, reply.thinking, self._agent_id, kind="thinking")
            self._hub.reply(
                doc, section_id, "", self._agent_id, comment_id=comment_id, comment_state="answered"
            )
            return True

        # The thinking reply (adr/0047), when present, is posted before the
        # final reply -- it reflects a step that happened earlier in the
        # model's own turn -- and only ever exists as an extra reply; a
        # bridge/turn with no thinking content posts exactly the one final
        # reply, same as before this field existed.
        if reply.thinking:
            self._hub.reply(doc, section_id, reply.thinking, self._agent_id, kind="thinking")
        self._hub.reply(doc, section_id, reply.text, self._agent_id, comment_id=comment_id)
        return True

    def _handle_hand_over(self, doc: str, doc_state: _DocState, line: dict[str, Any]) -> None:
        hand_over_id = cast(str, line["id"])
        try:
            if not self._is_open_hand_over(doc, hand_over_id):
                return
        except Exception as e:
            logger.error("doc %s: reading hand-over state failed: %s", doc, e)
            if self._answer_hand_over(doc, hand_over_id):
                self._report_failed_hand_over(doc, HAND_OVER_STATE_READ_REASON)
            return
        try:
            note = self._produce_hand_over_note(doc, doc_state, hand_over_id)
            self._hub.propose_shared_note(doc, note)
        except Exception as e:
            logger.error("doc %s: hand-over %s failed: %s", doc, hand_over_id, e)
            self._report_failed_hand_over(doc, str(e) or type(e).__name__)
        self._answer_hand_over(doc, hand_over_id)

    def _is_open_hand_over(self, doc: str, hand_over_id: str) -> bool:
        current = self._hub.open_hand_over(doc)
        if current is None:
            return False
        return bool(current.get("id") == hand_over_id and current.get("status") == HAND_OVER_PENDING_STATUS)

    def _produce_hand_over_note(self, doc: str, doc_state: _DocState, hand_over_id: str) -> str:
        if doc_state.paused:
            raise RuntimeError(HAND_OVER_PAUSED_REASON)
        prompt = HAND_OVER_PROMPT_TEMPLATE.format(
            doc=doc, hand_over_id=hand_over_id, state_route=STATE_ROUTE
        )
        prefix, signature = self._instructions_prefix(doc, doc_state)
        try:
            reply = self._bridge.send(doc, prefix + prompt, FALLBACK_SECTION_ID, hand_over_id)
        except BridgeCrashed:
            doc_state.paused = True
            doc_state.instructions_signature_sent = None
            raise
        if prefix:
            doc_state.instructions_signature_sent = signature
        if reply.posted_own_reply:
            raise RuntimeError(HAND_OVER_POSTED_OWN_REPLY_REASON)
        if not reply.text.strip():
            raise RuntimeError(HAND_OVER_EMPTY_NOTE_REASON)
        return reply.text

    def _report_failed_hand_over(self, doc: str, reason: str) -> None:
        try:
            self._hub.reply(
                doc, FALLBACK_SECTION_ID, HAND_OVER_FAILED_REPLY.format(reason=reason), self._agent_id
            )
        except Exception as e:
            logger.error("doc %s: reporting the failed hand-over failed: %s", doc, e)

    def _answer_hand_over(self, doc: str, hand_over_id: str) -> bool:
        try:
            self._hub.answer_hand_over(doc, hand_over_id, self._agent_id)
        except Exception as e:
            logger.error("doc %s: hand-over answer %s failed: %s", doc, hand_over_id, e)
            return False
        return True

    def _report_failed_creation(self, doc: str, line: dict[str, Any], error: Exception) -> None:
        title = line.get(NEW_SECTION_TITLE_FIELD) or line.get(NEW_ITEM_TITLE_FIELD)
        reason = self._hub_error_reason(error)
        try:
            self._hub.land(doc, FALLBACK_SECTION_ID, line["id"])
            self._hub.reply(
                doc,
                FALLBACK_SECTION_ID,
                SECTION_NOT_CREATED_REPLY.format(title=title, reason=reason),
                self._agent_id,
                comment_id=line["id"],
            )
        except Exception as e:
            logger.error("doc %s: reporting failed creation for %s failed: %s", doc, line["id"], e)

    @staticmethod
    def _hub_error_reason(error: Exception) -> str:
        response = getattr(error, "response", None)
        if response is not None:
            try:
                return str(response.json()[HUB_ERROR_FIELD])
            except (ValueError, KeyError, TypeError):
                pass
        return str(error)

    def _resolve_section_id(self, doc: str, line: dict[str, Any]) -> str:
        section_id = cast(str, line["section_id"])
        if line.get(NEW_SECTION_TITLE_FIELD):
            return self._hub.create_section(doc, line[NEW_SECTION_TITLE_FIELD], self._agent_id)
        if line.get(NEW_ITEM_TITLE_FIELD):
            return self._hub.create_item(
                doc, section_id, line[NEW_ITEM_TITLE_FIELD], self._agent_id
            )
        return section_id

    def stop_all(self, timeout: float | None = 2.0) -> None:
        """Signals every currently-running doc worker thread to stop after
        its current cycle and waits for them to exit. Not part of the
        externally-observed per-doc behavior (no stop_listening line is
        posted) -- just this process's own clean shutdown/test-teardown
        path; production shutdown today is still "kill the process", same
        as before this change."""
        with self._lock:
            doc_states = list(self._docs.values())
        for doc_state in doc_states:
            doc_state.stop_event.set()
        for doc_state in doc_states:
            if doc_state.thread is not None:
                doc_state.thread.join(timeout=timeout)

    def run_forever(
        self,
        require_marker: bool = True,
        poll_interval_seconds: float = DEFAULT_POLL_INTERVAL_SECONDS,
        max_iterations: int | None = None,
    ) -> None:
        self._poll_interval_seconds = poll_interval_seconds
        iterations = 0
        while max_iterations is None or iterations < max_iterations:
            self.poll_once(require_marker=require_marker)
            iterations += 1
            if max_iterations is None or iterations < max_iterations:
                time.sleep(poll_interval_seconds)
