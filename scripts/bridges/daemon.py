"""The push-daemon polling loop driving a `Bridge` from the hub's existing
HTTP API (ADR 0044). This process holds no state the hub doesn't already
expose: if it's killed and restarted, each doc's own `GET /api/comments`
catch-up (no `since_id` the first time) replays whatever was missed, same
as any other agent reconnecting (ADR 0029). A restart does lose this
process's own in-memory `since_id`/pause bookkeeping and any running `pi`
subprocess -- a comment already landed *and* replied before the restart is
never redone (landing is idempotent, ADR 0035), but one that was landed yet
not fed/replied before a crash is reprocessed as if new on the next poll.
Accepted, documented gap, not a silent loss: it's always visible again via
`GET /api/comments`.

Which groups get watched is itself discovered, not configured: every
`poll_once()` cycle re-polls `GET /api/groups` (`refresh_watched_groups`)
and starts watching (`watch_group`) any group not already watched that
currently matches the configured filter -- either "name starts with the
`pi-` prefix" or "every group, unfiltered" depending on
`require_marker`. A group already being watched is never re-registered
(`_watched_groups` dedup), and a group that stops matching is never
un-watched -- only an explicit `stop_listening` control line drops any
watch in this daemon, at either the doc or group level.

Per-doc handling of one notification line, in order:

1. `stop_listening` whose `agent_id` matches ours: drop the watch for that
   doc. (We never register for a group's own `events.jsonl` stream --
   see `watch_group`'s docstring for why new docs are picked up by polling
   `GET /api/docs?group=` instead.)
2. Anything else lacking a `text`/`section_id` (e.g. `tag_request`): no
   opinion, skipped -- unlike the SKILL.md agent loop, this bridge never
   applies tags, creates sections, or makes any edit/discuss judgment call.
3. A normal comment: always landed first (`POST /api/comment/land`), so it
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
   - otherwise: fed verbatim to `Bridge.send()`. A `BridgeCrashed` pauses
     the doc and posts the crash-flag reply; a normal reply posts pi's own
     response text back, verbatim, via `POST /api/reply`.
"""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any

from bridges.base import Bridge, BridgeCrashed
from bridges.hub_client import HubClient, UnknownSinceId

logger = logging.getLogger("pi_bridge")

RESTART_KEYWORD = "restart"

CRASH_REPLY = (
    "pi-rpc bridge: the Pi process for this doc crashed and has been "
    "paused -- say 'restart' to resume."
)
RESTART_REPLY = "pi-rpc bridge: restarted the Pi process for this doc."


@dataclass
class _DocState:
    since_id: str | None = None
    paused: bool = False


class PiBridgeDaemon:
    def __init__(self, hub: HubClient, bridge: Bridge, agent_id: str):
        self._hub = hub
        self._bridge = bridge
        self._agent_id = agent_id
        self._docs: dict[str, _DocState] = {}
        self._watched_groups: set[str] = set()

    def watch_doc(self, doc: str) -> None:
        if doc not in self._docs:
            self._hub.listen(doc, self._agent_id)
            self._docs[doc] = _DocState()

    def watch_group(self, group: str) -> None:
        # Registers as a group listener (so a human watching listeners.json
        # can see this bridge is active) and picks up every doc currently in
        # the group. New docs joining later are picked up by re-polling
        # GET /api/docs?group= every poll_once() cycle instead of tailing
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

    def poll_once(self, require_marker: bool = True) -> None:
        self.refresh_watched_groups(require_marker)
        for doc, doc_state in list(self._docs.items()):
            self._poll_doc(doc, doc_state)

    def _poll_doc(self, doc: str, doc_state: _DocState) -> None:
        try:
            lines = self._hub.poll_comments(doc, since_id=doc_state.since_id)
        except UnknownSinceId:
            logger.warning("doc %s: stale since_id, catching up from scratch", doc)
            doc_state.since_id = None
            lines = self._hub.poll_comments(doc, since_id=None)

        for line in lines:
            self._handle_line(doc, doc_state, line)
            doc_state.since_id = line["id"]

    def _handle_line(self, doc: str, doc_state: _DocState, line: dict[str, Any]) -> None:
        if line.get("type") == "stop_listening":
            if line.get("agent_id") == self._agent_id:
                logger.info("doc %s: stop_listening for %s, dropping watch", doc, self._agent_id)
                self._docs.pop(doc, None)
            return

        if "text" not in line or not line.get("section_id"):
            return  # a control line this bridge has no opinion on (tag_request, task_done, ...)

        section_id = line["section_id"]
        text = line["text"] or ""
        comment_id = line["id"]

        try:
            self._hub.land(doc, section_id, comment_id)
        except Exception as e:
            # A hub-API failure here (e.g. httpx.HTTPStatusError from a 404
            # on POST /api/comment/land) must stay scoped to this one doc's
            # line, same isolation discipline as BridgeCrashed below -- it
            # must never propagate out of _poll_doc/poll_once and take down
            # every other doc this daemon is serving.
            logger.error("doc %s: comment/land failed for comment %s: %s", doc, comment_id, e)
            return

        if doc_state.paused:
            if RESTART_KEYWORD in text.lower():
                self._bridge.restart(doc)
                doc_state.paused = False
                self._hub.reply(doc, section_id, RESTART_REPLY, self._agent_id)
            return

        try:
            reply_text = self._bridge.send(doc, text)
        except BridgeCrashed as e:
            doc_state.paused = True
            logger.error("doc %s: pi process crashed: %s", doc, e)
            self._hub.reply(doc, section_id, CRASH_REPLY, self._agent_id)
            return

        self._hub.reply(doc, section_id, reply_text, self._agent_id)

    def run_forever(
        self,
        require_marker: bool = True,
        poll_interval_seconds: float = 1.5,
        max_iterations: int | None = None,
    ) -> None:
        iterations = 0
        while max_iterations is None or iterations < max_iterations:
            self.poll_once(require_marker=require_marker)
            iterations += 1
            if max_iterations is None or iterations < max_iterations:
                time.sleep(poll_interval_seconds)
