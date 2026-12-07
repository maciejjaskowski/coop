"""Tests for bridges/daemon.py's polling push-daemon loop (ADR 0044). Not
part of the main pytest suite (see agents/TESTING.md "Standalone
operational scripts" -- same precedent as scripts/test_collect_metrics.py):
run directly with `.venv/bin/python -m pytest scripts/bridges/`.

Exercises the daemon against the real hub app through FastAPI's
`TestClient` (itself an `httpx.Client` subclass, so `HubClient` needs no
special-casing) with `storage.DATA_DIR` pointed at a tmp dir -- real file
I/O for `state.json`/`comments.jsonl`, same as the main suite's own
conftest.py, just redefined locally here since tests/conftest.py isn't on
this file's collection path. Only the `Bridge` itself is faked (a
`FakeBridge`, not a real `pi` subprocess -- that wire-protocol plumbing is
scripts/bridges/test_pi_rpc.py's job), per "feature tests fake only the
minimal parts needed."

Since each doc's own poll/land/feed/reply loop now runs on its own
worker thread (started by `watch_doc`) instead of being driven inline by
`poll_once()`, most of these tests use a small `poll_interval_seconds` and
`_wait_until` (poll-with-timeout) to observe the eventually-consistent
result of that thread's own loop, rather than asserting immediately after a
single `poll_once()` call the way the old single-threaded loop allowed.
`poll_once()` itself now only drives discovery (`refresh_watched_groups`),
so the group/marker-filtering tests below, which only exercise discovery,
still call it directly and assert synchronously.
"""
import json
import os
import sys
import threading
import time
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # scripts/

from interactive_docs import storage  # noqa: E402
from interactive_docs.app import app  # noqa: E402

from bridges.base import Bridge, BridgeCrashed, BridgeReply  # noqa: E402
from bridges.daemon import PiBridgeDaemon  # noqa: E402
from bridges.hub_client import HubClient  # noqa: E402
from bridges.pi_rpc import PiRpcBridge  # noqa: E402

AGENT_ID = "pi-rpc-bridge"
TEST_POLL_INTERVAL_SECONDS = 0.02
LOADED_MACHINE_WAIT_SECONDS = 10.0


def _wait_until(condition, timeout=2.0, interval=0.01):
    # `condition` here typically re-reads a doc's state over HTTP while that
    # same doc's own worker thread may be mid-write (land/reply) to it --
    # transient read errors from that overlap (e.g. a torn read racing a
    # non-atomic state.json write) are retried here rather than failing the
    # assertion outright, since what this helper is actually proving is
    # "eventually true", not "true on every individual poll".
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            if condition():
                return
        except Exception:
            pass
        time.sleep(interval)
    assert condition(), f"condition not met within {timeout}s"


PI_POSTING_REPLY_WITHOUT_FAIL_FLAG = """\
import sys, json
def emit(record):
    sys.stdout.write(json.dumps(record) + "\\n")
for line in sys.stdin:
    req = json.loads(line)
    emit({"id": req["id"], "type": "response", "command": "prompt", "success": True, "data": {"disposition": "started"}})
    command = "curl -s -X POST http://127.0.0.1:8123/api/reply -d '{}'"
    emit({"type": "tool_execution_start", "toolCallId": "c1", "toolName": "bash", "args": {"command": command}})
    emit({"type": "tool_execution_end", "toolCallId": "c1", "toolName": "bash", "isError": False})
    emit({"type": "message_update", "assistantMessageEvent": {"type": "text_delta", "delta": "closing text"}})
    emit({"type": "agent_settled", "aborted": False})
    sys.stdout.flush()
"""


class FakeBridge(Bridge):
    """A controllable stand-in for PiRpcBridge -- this suite is about the
    daemon's own landing/feeding/reply/pause orchestration, not pi's real
    subprocess wire protocol."""

    def __init__(self):
        self.sent: list[tuple[str, str, str]] = []
        self.crash_next: set[str] = set()
        self._paused: set[str] = set()
        # doc -> thinking text to return on that doc's next send(), consumed
        # once (same one-shot shape as crash_next).
        self.thinking_next: dict[str, str] = {}
        self.own_reply_next: dict[str, str] = {}
        self.comment_ids_sent: list[str] = []

    def send(self, doc, text, section_id, comment_id, post_thinking=None):
        if doc in self.crash_next:
            self.crash_next.discard(doc)
            self._paused.add(doc)
            raise BridgeCrashed("boom")
        self.sent.append((doc, text, section_id))
        self.comment_ids_sent.append(comment_id)
        thinking = self.thinking_next.pop(doc, "")
        own_reply_text = self.own_reply_next.pop(doc, None)
        if own_reply_text is not None:
            if thinking and post_thinking is not None:
                post_thinking(thinking)
                thinking = ""
            hub_reply = {"doc": doc, "section_id": section_id, "text": own_reply_text, "agent_id": "pi", "comment_id": comment_id}
            _HUB_FOR_FAKE_PI.post("/api/reply", json=hub_reply).raise_for_status()
            return BridgeReply(thinking=thinking, text="I posted a reply.", posted_own_reply=True)
        return BridgeReply(thinking=thinking, text=f"reply:{text}")

    def restart(self, doc):
        self._paused.discard(doc)

    def is_paused(self, doc):
        return doc in self._paused


@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    return tmp_path


_HUB_FOR_FAKE_PI: TestClient


@pytest.fixture
def client(data_dir):
    global _HUB_FOR_FAKE_PI
    _HUB_FOR_FAKE_PI = TestClient(app)
    return _HUB_FOR_FAKE_PI


@pytest.fixture
def doc(client):
    response = client.post("/api/docs", json={"title": "Pi Dev Doc"})
    assert response.status_code == 200
    return response.json()["slug"]


def _post_comment(client, doc, section_id, text):
    resp = client.post("/api/comment", json={"doc": doc, "section_id": section_id, "text": text})
    assert resp.status_code == 200


def _section(client, doc, section_id):
    state = client.get("/api/state", params={"doc": doc}).json()
    return next(s for s in state["sections"] if s["id"] == section_id)


@pytest.fixture
def make_daemon():
    # Each doc's own worker thread now runs continuously once watch_doc
    # starts it (see daemon.py's module docstring), rather than only
    # advancing when a test calls poll_once() -- so every daemon built here
    # is torn down (stop_all()) at the end of the test that created it, to
    # avoid a lingering thread from one test still polling a TestClient/tmp
    # data dir that the next test's fixtures have already replaced.
    daemons = []

    def _make(hub, bridge, agent_id=AGENT_ID, poll_interval_seconds=TEST_POLL_INTERVAL_SECONDS):
        created = PiBridgeDaemon(
            hub, bridge, agent_id=agent_id, poll_interval_seconds=poll_interval_seconds
        )
        daemons.append(created)
        return created

    yield _make

    for created in daemons:
        created.stop_all()


def test_comment_is_landed_and_reply_posted_verbatim(client, doc, make_daemon):
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_comment(client, doc, "general", "hello pi")

    # Wait on the hub-visible reply, the last step of the line's handling --
    # not on bridge.sent, which flips true slightly before the reply is
    # actually posted to the hub.
    _wait_until(
        lambda: any(
            r["text"] == "reply:hello pi" for r in _section(client, doc, "general")["replies"]
        )
    )
    assert bridge.sent == [(doc, "hello pi", "general")]  # fed verbatim, no interpretation
    general = _section(client, doc, "general")
    assert any(c["text"] == "hello pi" for c in general["comments"])  # landed, ADR 0035


def test_thinking_reply_is_posted_before_the_final_reply(client, doc, make_daemon):
    # adr/0047: a non-empty thinking text becomes its own, separate
    # kind="thinking" reply, posted before the ordinary final reply.
    bridge = FakeBridge()
    bridge.thinking_next[doc] = "pondering..."
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_comment(client, doc, "general", "hello pi")

    _wait_until(
        lambda: any(
            r["text"] == "reply:hello pi" for r in _section(client, doc, "general")["replies"]
        )
    )
    replies = _section(client, doc, "general")["replies"]
    kinds_and_texts = [(r.get("kind"), r["text"]) for r in replies]
    assert kinds_and_texts == [("thinking", "pondering..."), (None, "reply:hello pi")]


def test_adr_0047_unhanded_thinking_is_posted_before_final_reply(client, doc, make_daemon):
    class NonHandingBridge(FakeBridge):
        def send(self, doc, text, section_id, comment_id, post_thinking=None):
            return BridgeReply(thinking="late thinking", text="the answer")

    daemon = make_daemon(HubClient(client), NonHandingBridge())
    daemon.watch_doc(doc)

    _post_comment(client, doc, "general", "hello")

    _wait_until(lambda: len(_section(client, doc, "general")["replies"]) == 2)
    replies = _section(client, doc, "general")["replies"]
    assert [(r.get("kind"), r["text"]) for r in replies] == [
        ("thinking", "late thinking"),
        (None, "the answer"),
    ]


def test_no_extra_reply_posted_when_there_is_no_thinking_content(client, doc, make_daemon):
    # Today's single-reply behavior, preserved exactly: no thinking text
    # means no "thinking" reply is posted at all, not even an empty one.
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_comment(client, doc, "general", "hello pi")

    _wait_until(
        lambda: any(
            r["text"] == "reply:hello pi" for r in _section(client, doc, "general")["replies"]
        )
    )
    replies = _section(client, doc, "general")["replies"]
    assert len(replies) == 1
    assert replies[0].get("kind") is None


NEW_SECTION_DOC_SECTION_ID = "__doc__"


def _post_new_node_comment(client, doc, section_id, text, **title_field):
    resp = client.post(
        "/api/comment",
        json={"doc": doc, "section_id": section_id, "text": text, **title_field},
    )
    assert resp.status_code == 200


def test_new_section_comment_creates_the_section_then_lands_and_replies_in_it(
    client, doc, make_daemon
):
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_new_node_comment(
        client, doc, NEW_SECTION_DOC_SECTION_ID, "first words", new_section_title="Fresh Section"
    )

    _wait_until(
        lambda: any(
            r["text"] == "reply:first words"
            for r in _section(client, doc, "fresh-section")["replies"]
        )
    )
    assert bridge.sent == [(doc, "first words", "fresh-section")]
    created = _section(client, doc, "fresh-section")
    assert created["title"] == "Fresh Section"
    assert any(c["text"] == "first words" for c in created["comments"])


def test_new_item_comment_creates_the_item_under_its_parent_then_replies_in_it(
    client, doc, make_daemon
):
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_new_node_comment(
        client, doc, "general", "nested words", new_item_title="Nested Thread"
    )

    _wait_until(lambda: bridge.sent == [(doc, "nested words", "nested-thread")])
    parent = _section(client, doc, "general")
    assert [item["id"] for item in parent["items"]] == ["nested-thread"]
    _wait_until(
        lambda: any(
            r["text"] == "reply:nested words"
            for r in _section(client, doc, "general")["items"][0]["replies"]
        )
    )


def test_failed_section_creation_lands_the_comment_in_general_and_reports_why(
    client, doc, make_daemon
):
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_new_node_comment(
        client, doc, NEW_SECTION_DOC_SECTION_ID, "no slug", new_section_title="!!!"
    )
    _post_comment(client, doc, "general", "still alive")

    _wait_until(lambda: bridge.sent == [(doc, "still alive", "general")])
    general = _section(client, doc, "general")
    assert any(c["text"] == "no slug" for c in general["comments"])
    failure_replies = [r["text"] for r in general["replies"] if "not created" in r["text"]]
    assert len(failure_replies) == 1
    assert "!!!" in failure_replies[0]
    assert "empty slug" in failure_replies[0]


def test_failed_item_creation_lands_the_comment_in_general_and_reports_why(
    client, doc, make_daemon
):
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_new_node_comment(client, doc, "general", "no slug item", new_item_title="!!!")
    _post_comment(client, doc, "general", "still alive")

    _wait_until(lambda: bridge.sent == [(doc, "still alive", "general")])
    general = _section(client, doc, "general")
    assert any(c["text"] == "no slug item" for c in general["comments"])
    failure_replies = [r["text"] for r in general["replies"] if "not created" in r["text"]]
    assert len(failure_replies) == 1
    assert "!!!" in failure_replies[0]
    assert "empty slug" in failure_replies[0]


class _FailureReportRefusingHubClient(HubClient):
    def reply(self, doc, section_id, text, *args, **kwargs):
        if "not created" in text:
            raise RuntimeError("reply refused")
        return super().reply(doc, section_id, text, *args, **kwargs)


def test_failed_reply_reporting_a_failed_creation_keeps_the_worker_running(
    client, doc, make_daemon
):
    bridge = FakeBridge()
    daemon = make_daemon(_FailureReportRefusingHubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_new_node_comment(
        client, doc, NEW_SECTION_DOC_SECTION_ID, "no slug", new_section_title="!!!"
    )
    _post_comment(client, doc, "general", "still alive")

    _wait_until(lambda: bridge.sent == [(doc, "still alive", "general")])
    general = _section(client, doc, "general")
    assert any(c["text"] == "no slug" for c in general["comments"])
    assert not any("not created" in r["text"] for r in general["replies"])


def test_crash_lands_the_comment_but_pauses_and_flags_the_doc(client, doc, make_daemon):
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)
    bridge.crash_next.add(doc)

    _post_comment(client, doc, "general", "trigger crash")

    # Wait on the hub-visible crash reply, the last step of the line's
    # handling -- not on daemon._docs[doc].paused, which flips true slightly
    # before that reply is actually posted to the hub.
    _wait_until(
        lambda: any(
            "crashed" in r["text"] for r in _section(client, doc, "general")["replies"]
        )
    )
    assert daemon._docs[doc].paused
    general = _section(client, doc, "general")
    assert any(c["text"] == "trigger crash" for c in general["comments"])


def test_crash_on_one_doc_does_not_stop_other_docs_from_being_served(client, data_dir, make_daemon):
    # The actual regression this proves can't happen again: a doc whose
    # underlying process fails to start even (e.g. the configured pi command
    # isn't found on PATH) must only pause that one doc -- not take down
    # that doc's own worker thread in a way that affects any other doc's
    # thread in this same daemon process.
    resp_a = client.post("/api/docs", json={"title": "Doc A"})
    doc_a = resp_a.json()["slug"]
    resp_b = client.post("/api/docs", json={"title": "Doc B"})
    doc_b = resp_b.json()["slug"]

    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc_a)
    daemon.watch_doc(doc_b)
    bridge.crash_next.add(doc_a)

    _post_comment(client, doc_a, "general", "trigger crash")
    _post_comment(client, doc_b, "general", "hello from doc b")

    _wait_until(lambda: daemon._docs[doc_a].paused)
    # Wait on doc b's hub-visible reply, not bridge.sent, which flips true
    # slightly before that reply is actually posted to the hub.
    _wait_until(
        lambda: any(
            r["text"] == "reply:hello from doc b"
            for r in _section(client, doc_b, "general")["replies"]
        )
    )
    assert not daemon._docs[doc_b].paused
    assert bridge.sent == [(doc_b, "hello from doc b", "general")]  # doc b still fed normally

    # doc b keeps working later too, undisturbed by doc a's pause.
    _post_comment(client, doc_b, "general", "still alive")
    _wait_until(
        lambda: bridge.sent == [(doc_b, "hello from doc b", "general"), (doc_b, "still alive", "general")]
    )


def test_hub_land_failure_on_one_doc_does_not_stop_other_docs_from_being_served(
    client, data_dir, make_daemon
):
    # The regression this proves can't happen again: self._hub.land()
    # raising (e.g. httpx.HTTPStatusError from a 404 on POST
    # /api/comment/land, as actually happened in prod) must stay scoped to
    # that one doc's worker thread -- not affect any other doc's own thread
    # in this same daemon process. Previously this was proven by a single
    # synchronous poll_once() call driving both docs inline; now each doc's
    # thread polls independently, so we wait for each doc's own outcome.
    resp_a = client.post("/api/docs", json={"title": "Doc A"})
    doc_a = resp_a.json()["slug"]
    resp_b = client.post("/api/docs", json={"title": "Doc B"})
    doc_b = resp_b.json()["slug"]

    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc_a)
    daemon.watch_doc(doc_b)

    real_land = daemon._hub.land

    def failing_land(doc, section_id, comment_id):
        if doc == doc_a:
            raise RuntimeError("404 Not Found")
        return real_land(doc, section_id, comment_id)

    daemon._hub.land = failing_land

    _post_comment(client, doc_a, "general", "trigger land failure")
    _post_comment(client, doc_b, "general", "hello from doc b")

    # Wait on doc b's hub-visible reply, not bridge.sent, which flips true
    # slightly before that reply is actually posted to the hub.
    _wait_until(
        lambda: any(
            r["text"] == "reply:hello from doc b"
            for r in _section(client, doc_b, "general")["replies"]
        )
    )
    assert bridge.sent == [(doc_b, "hello from doc b", "general")]  # doc b still fed normally

    # doc b keeps working later too, undisturbed by doc a's failure.
    _post_comment(client, doc_b, "general", "still alive")
    _wait_until(
        lambda: bridge.sent == [(doc_b, "hello from doc b", "general"), (doc_b, "still alive", "general")]
    )


def test_paused_doc_lands_but_does_not_feed_until_restart_comment(client, doc, make_daemon):
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)
    bridge.crash_next.add(doc)
    _post_comment(client, doc, "general", "trigger crash")
    _wait_until(lambda: daemon._docs[doc].paused)

    _post_comment(client, doc, "general", "ignored while paused")

    def _landed_ignored_comment():
        general = _section(client, doc, "general")
        return any(c["text"] == "ignored while paused" for c in general["comments"])

    _wait_until(_landed_ignored_comment)  # still landed even while paused
    assert bridge.sent == []  # never fed to the bridge while paused

    _post_comment(client, doc, "general", "please restart now")
    # Wait on the hub-visible restart confirmation, not
    # daemon._docs[doc].paused, which flips false slightly before that reply
    # is actually posted to the hub.
    _wait_until(
        lambda: any(
            "restarted" in r["text"] for r in _section(client, doc, "general")["replies"]
        )
    )
    assert not daemon._docs[doc].paused
    assert bridge.sent == []  # the restart trigger itself is not fed to pi


def test_group_watch_picks_up_docs_added_after_watch_starts(client, data_dir, make_daemon):
    client.post("/api/docs", json={"title": "Doc 1", "group": "team-docs"})
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_group("team-docs")

    response = client.post("/api/docs", json={"title": "Doc 2", "group": "team-docs"})
    slug2 = response.json()["slug"]
    assert slug2 not in daemon._docs  # not watched until the next poll

    # require_marker=False: "team-docs" carries no "pi-" prefix, so under the
    # default filter the discovery layer would never re-touch this group's
    # docs on its own -- this test is about watch_group's own per-cycle doc
    # refresh (poll_once -> refresh_watched_groups -> watch_group, which
    # re-lists a still-watched group's docs every call), not about marker
    # filtering, which the test_marker_filtering_* tests cover separately.
    daemon.poll_once(require_marker=False)
    assert slug2 in daemon._docs


def _seed_group(client, group):
    # /api/listen-group preserves the raw name as given (groups.py's
    # _group_dir uses storage.safe_name, not storage.slugify, for that one
    # route), unlike POST /api/docs and POST /api/groups which both slugify
    # their `group` field first. Seeding through it here lets a test pass an
    # already-slug-shaped name straight through, to exercise the marker
    # filter in isolation from slugify's own lowercasing/character-stripping
    # -- see test_marker_filtering_matches_a_group_created_through_the_normal_slugify_path
    # below for the same filter exercised end-to-end through the hub's
    # normal, slugifying doc/group-creation routes instead.
    resp = client.post("/api/listen-group", json={"group": group, "agent_id": "seed"})
    assert resp.status_code == 200


def test_marker_filtering_on_only_watches_groups_with_the_pi_prefix(client, data_dir):
    _seed_group(client, "pi-team")
    _seed_group(client, "backend-stuff")
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)

    daemon.poll_once(require_marker=True)

    assert daemon._watched_groups == {"pi-team"}


def test_marker_filtering_off_watches_every_group_including_unmarked_ones(client, data_dir):
    _seed_group(client, "pi-team")
    _seed_group(client, "backend-stuff")
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)

    daemon.poll_once(require_marker=False)

    assert daemon._watched_groups == {"pi-team", "backend-stuff"}


def test_marker_filtering_matches_a_group_created_through_the_normal_slugify_path(client, data_dir):
    # Unlike the other marker-filtering tests (seeded raw, via
    # /api/listen-group, to isolate the filter from slugify's own
    # behavior), this one goes through the hub's normal doc-creation route,
    # which slugifies the `group` field (lowercases, collapses anything
    # outside letters/digits to a hyphen) before the group ever reaches
    # storage. "PI Team" settles into "pi-team" and so still qualifies;
    # "Backend Stuff" settles into "backend-stuff" and does not -- this is
    # the reachable, intended path the marker rule is meant to serve.
    client.post("/api/docs", json={"title": "Doc 1", "group": "PI Team"})
    client.post("/api/docs", json={"title": "Doc 2", "group": "Backend Stuff"})
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)

    daemon.poll_once(require_marker=True)

    assert daemon._watched_groups == {"pi-team"}


def test_a_new_matching_group_created_mid_run_is_picked_up_on_a_later_poll(client, data_dir):
    _seed_group(client, "pi-team")
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)

    daemon.poll_once(require_marker=True)
    assert daemon._watched_groups == {"pi-team"}

    _seed_group(client, "pi-other")
    daemon.poll_once(require_marker=True)
    assert daemon._watched_groups == {"pi-team", "pi-other"}


def test_repolling_an_already_watched_group_does_not_reissue_listen_group(client, data_dir):
    _seed_group(client, "pi-team")
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)

    listen_group_calls = []
    real_listen_group = daemon._hub.listen_group

    def counting_listen_group(group, agent_id):
        listen_group_calls.append(group)
        return real_listen_group(group, agent_id)

    daemon._hub.listen_group = counting_listen_group

    daemon.poll_once(require_marker=True)
    daemon.poll_once(require_marker=True)
    daemon.poll_once(require_marker=True)

    assert listen_group_calls == ["pi-team"]  # only issued once, not once per poll cycle


def test_discovery_survives_a_hub_failure_and_recovers_on_the_next_cycle(client, data_dir):
    # The regression this proves can't happen again: a transient hub outage
    # (e.g. an httpx connection error from list_groups while the hub process
    # is restarting) surfacing from refresh_watched_groups must cost
    # discovery one skipped poll_once() cycle, not the whole bridge
    # process -- every doc's worker thread is daemon=True, so this process
    # dying would silently kill every other doc's thread along with it, not
    # just the one discovery cycle that actually failed.
    _seed_group(client, "pi-team")
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)

    real_list_groups = daemon._hub.list_groups
    should_fail = [True]

    def flaky_list_groups():
        if should_fail[0]:
            should_fail[0] = False
            raise RuntimeError("hub unreachable")
        return real_list_groups()

    daemon._hub.list_groups = flaky_list_groups

    daemon.poll_once(require_marker=True)  # discovery fails, but must not raise
    assert daemon._watched_groups == set()

    daemon.poll_once(require_marker=True)  # next cycle recovers normally
    assert daemon._watched_groups == {"pi-team"}


def test_stop_listening_for_our_agent_id_drops_the_watch(client, doc, make_daemon):
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    client.post("/api/listeners/clear", json={"doc": doc, "agent_id": AGENT_ID})
    # doc's own worker thread, not poll_once() (discovery-only now), reads
    # the stop_listening line and drops the watch.
    _wait_until(lambda: doc not in daemon._docs)


def test_stale_since_id_recovers_by_catching_up_from_scratch(client, doc, make_daemon):
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    daemon._docs[doc].since_id = "does-not-exist"
    _post_comment(client, doc, "general", "hi")

    _wait_until(lambda: bridge.sent == [(doc, "hi", "general")])


def test_persisted_cursor_survives_a_restart_and_is_not_replayed(client, doc, tmp_path):
    # The real production bug this proves can't happen again: without a
    # persisted cursor, a second daemon instance (standing in for the same
    # process restarted) would default to since_id=None and replay every
    # comment already handled by the first instance -- re-feeding it to the
    # bridge and re-replying, every single restart.
    cursor_path = tmp_path / "cursor.json"
    bridge = FakeBridge()
    first = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID, cursor_path=cursor_path)
    first.watch_doc(doc)

    _post_comment(client, doc, "general", "hello pi")
    _wait_until(lambda: bridge.sent == [(doc, "hello pi", "general")])
    first.stop_all()

    # A second daemon instance, pointed at the same checkpoint file --
    # simulating this process being killed and restarted.
    second = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID, cursor_path=cursor_path)
    try:
        second.watch_doc(doc)
        # No new comment is posted here -- if the second instance replayed
        # "hello pi" (the bug), bridge.sent would grow to two entries. Give
        # its worker thread a few poll cycles to (wrongly) do so before
        # asserting it didn't.
        time.sleep(TEST_POLL_INTERVAL_SECONDS * 10)
        assert bridge.sent == [(doc, "hello pi", "general")]  # not re-fed/re-replied

        # The cursor did resume from where the first instance left off, not
        # from scratch: a genuinely new comment is still handled normally.
        _post_comment(client, doc, "general", "still works after restart")
        _wait_until(
            lambda: bridge.sent
            == [(doc, "hello pi", "general"), (doc, "still works after restart", "general")]
        )
    finally:
        second.stop_all()


def test_persisted_cursor_falls_back_to_full_catch_up_when_unknown(client, doc, tmp_path):
    # Mirrors test_stale_since_id_recovers_by_catching_up_from_scratch above,
    # but for a cursor reloaded from the checkpoint *file* rather than one
    # already in memory -- e.g. the doc's comments.jsonl was reset hub-side
    # after the cursor was persisted.
    cursor_path = tmp_path / "cursor.json"
    cursor_path.write_text(json.dumps({doc: "does-not-exist"}))

    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID, cursor_path=cursor_path)
    daemon.watch_doc(doc)
    try:
        _post_comment(client, doc, "general", "hi")
        _wait_until(lambda: bridge.sent == [(doc, "hi", "general")])
        # The stale entry was overwritten once real data flowed again.
        _wait_until(lambda: json.loads(cursor_path.read_text())[doc] != "does-not-exist")
    finally:
        daemon.stop_all()


BLOCKED_SEND_START_TIMEOUT_SECONDS = 10.0
BLOCKED_SEND_MAX_HOLD_SECONDS = 10.0
FAST_DOC_REPLY_TIMEOUT_SECONDS = 10.0


class _BlockedForOneDocBridge(Bridge):
    def __init__(self, blocked_doc: str):
        self._blocked_doc = blocked_doc
        self.blocked_send_started = threading.Event()
        self.release_blocked_send = threading.Event()
        self.blocked_send_returned = threading.Event()
        self._paused: set[str] = set()

    def send(self, doc, text, section_id, comment_id, post_thinking=None):
        if doc == self._blocked_doc:
            self.blocked_send_started.set()
            self.release_blocked_send.wait(timeout=BLOCKED_SEND_MAX_HOLD_SECONDS)
            self.blocked_send_returned.set()
        return BridgeReply(thinking="", text=f"reply:{text}")

    def restart(self, doc):
        self._paused.discard(doc)

    def is_paused(self, doc):
        return doc in self._paused


def test_adr_0044_a_blocked_docs_pi_reply_does_not_block_another_docs_reply(client, data_dir, make_daemon):
    doc_blocked = client.post("/api/docs", json={"title": "Blocked Doc"}).json()["slug"]
    doc_fast = client.post("/api/docs", json={"title": "Fast Doc"}).json()["slug"]

    bridge = _BlockedForOneDocBridge(blocked_doc=doc_blocked)
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc_blocked)
    daemon.watch_doc(doc_fast)

    _post_comment(client, doc_blocked, "general", "blocked one")

    def _fast_doc_replied():
        general = _section(client, doc_fast, "general")
        return any(r["text"] == "reply:fast one" for r in general["replies"])

    try:
        assert bridge.blocked_send_started.wait(timeout=BLOCKED_SEND_START_TIMEOUT_SECONDS), (
            "the blocked doc's send never started"
        )
        _post_comment(client, doc_fast, "general", "fast one")
        _wait_until(_fast_doc_replied, timeout=FAST_DOC_REPLY_TIMEOUT_SECONDS)
        assert not bridge.blocked_send_returned.is_set()
    finally:
        bridge.release_blocked_send.set()


class _FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def _last_seen(client, doc):
    return client.get("/api/state", params={"doc": doc}).json()["listeners"][0]["last_seen"]


def test_heartbeats_are_sent_per_watched_doc_at_the_configured_interval(client, doc, monkeypatch):
    fake_now = [datetime(2026, 1, 1, tzinfo=timezone.utc)]
    monkeypatch.setattr(storage, "utc_now", lambda: fake_now[0])
    clock = _FakeClock()
    daemon = PiBridgeDaemon(
        HubClient(client),
        FakeBridge(),
        agent_id=AGENT_ID,
        poll_interval_seconds=60,
        heartbeat_interval_seconds=30,
        clock=clock,
    )
    try:
        daemon.watch_doc(doc)
        daemon.poll_once()
        first = _last_seen(client, doc)

        fake_now[0] += timedelta(seconds=10)
        clock.now = 10
        daemon.poll_once()
        assert _last_seen(client, doc) == first

        fake_now[0] += timedelta(seconds=25)
        clock.now = 35
        daemon.poll_once()
        assert _last_seen(client, doc) == fake_now[0].isoformat(timespec="seconds")
    finally:
        daemon.stop_all()


def test_heartbeat_failure_does_not_break_the_poll_cycle(client, doc):
    class _FailingHub(HubClient):
        def heartbeat(self, doc, agent_id):
            raise RuntimeError("hub down")

    daemon = PiBridgeDaemon(_FailingHub(client), FakeBridge(), agent_id=AGENT_ID, poll_interval_seconds=60)
    try:
        daemon.watch_doc(doc)
        daemon.poll_once()
    finally:
        daemon.stop_all()


def test_agent_state_reaches_working_then_answered_with_the_real_bridge_flow(client, doc, make_daemon):
    states_seen_by_bridge: list[str | None] = []

    class _StateProbingBridge(FakeBridge):
        def send(self, doc, text, section_id, comment_id, post_thinking=None):
            comment = _section(client, doc, section_id)["comments"][-1]
            states_seen_by_bridge.append(comment.get("agent_state"))
            return super().send(doc, text, section_id, comment_id)

    class _RecordingHub(HubClient):
        def __init__(self, http):
            super().__init__(http)
            self.replies: list[dict[str, str | None]] = []

        def reply(self, doc, section_id, text, agent_id, kind=None, comment_id=None, comment_state=None):
            self.replies.append({"text": text, "comment_id": comment_id, "comment_state": comment_state})
            super().reply(doc, section_id, text, agent_id, kind, comment_id, comment_state)

    hub = _RecordingHub(client)
    daemon = make_daemon(hub, _StateProbingBridge())
    daemon.watch_doc(doc)
    _post_comment(client, doc, "general", "hello")

    _wait_until(lambda: _section(client, doc, "general")["comments"][-1].get("agent_state") == "answered")

    comment_id = _section(client, doc, "general")["comments"][-1]["id"]
    assert states_seen_by_bridge == ["working"]
    assert hub.replies == [
        {"text": "", "comment_id": comment_id, "comment_state": "working"},
        {"text": "reply:hello", "comment_id": comment_id, "comment_state": None},
    ]


def test_the_bridge_is_given_the_comment_id_of_the_comment_it_answers(client, doc, make_daemon):
    bridge = FakeBridge()
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_comment(client, doc, "general", "question")

    _wait_until(lambda: _section(client, doc, "general")["comments"][-1].get("agent_state") == "answered")
    assert bridge.comment_ids_sent == [_section(client, doc, "general")["comments"][-1]["id"]]


def test_a_turn_where_pi_replied_itself_gives_one_answer_with_its_thinking_and_answered_state(client, doc, make_daemon):
    bridge = FakeBridge()
    bridge.thinking_next[doc] = "pondering..."
    bridge.own_reply_next[doc] = "the real answer"
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_comment(client, doc, "general", "question")

    _wait_until(lambda: len(_section(client, doc, "general")["replies"]) == 2)
    section = _section(client, doc, "general")
    assert section["comments"][-1].get("agent_state") == "answered"
    assert [(r.get("kind"), r["text"]) for r in section["replies"]] == [
        ("thinking", "pondering..."),
        (None, "the real answer"),
    ]


def test_a_turn_where_pi_replied_itself_without_thinking_gives_one_answer_block(client, doc, make_daemon):
    bridge = FakeBridge()
    bridge.own_reply_next[doc] = "the real answer"
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_comment(client, doc, "general", "question")

    _wait_until(lambda: _section(client, doc, "general")["comments"][-1].get("agent_state") == "answered")
    replies = _section(client, doc, "general")["replies"]
    assert [(r.get("kind"), r["text"]) for r in replies] == [(None, "the real answer")]


def test_a_turn_where_pis_own_reply_post_was_not_counted_gives_one_answer_from_the_bridge(
    client, doc, make_daemon, tmp_path
):
    script = tmp_path / "pi_without_fail_flag.py"
    script.write_text(PI_POSTING_REPLY_WITHOUT_FAIL_FLAG)
    bridge = PiRpcBridge(pi_command=sys.executable, extra_args=(str(script),))
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc)

    _post_comment(client, doc, "general", "question")

    _wait_until(lambda: _section(client, doc, "general")["comments"][-1].get("agent_state") == "answered")
    replies = _section(client, doc, "general")["replies"]
    assert [(r.get("kind"), r["text"]) for r in replies] == [(None, "closing text")]


def _put_instructions(client, doc, variants):
    resp = client.put("/api/agent-instructions", json={"doc": doc, "variants": variants})
    assert resp.status_code == 200


def _wait_for_sent(bridge, count):
    _wait_until(lambda: len(bridge.sent) >= count)


def test_0056_active_instructions_are_given_with_the_first_comment_only_once(client, doc, make_daemon):
    _put_instructions(client, doc, [{"name": "terse", "text": "Be terse.", "active": True, "hooks": {"on_stop": "Summarise."}}])
    bridge = FakeBridge()
    make_daemon(HubClient(client), bridge).watch_doc(doc)

    _post_comment(client, doc, "general", "one")
    _wait_for_sent(bridge, 1)
    _post_comment(client, doc, "general", "two")
    _wait_for_sent(bridge, 2)

    first, second = bridge.sent[0][1], bridge.sent[1][1]
    assert "Be terse." in first
    assert '<hook event="on_stop">Summarise.</hook>' in first
    assert first.endswith("one")
    assert second == "two"


def test_0056_changed_instructions_are_given_again_with_the_next_comment(client, doc, make_daemon):
    _put_instructions(client, doc, [{"name": "a", "text": "Rule A.", "active": True}])
    bridge = FakeBridge()
    make_daemon(HubClient(client), bridge).watch_doc(doc)
    _post_comment(client, doc, "general", "one")
    _wait_for_sent(bridge, 1)

    _put_instructions(client, doc, [{"name": "a", "text": "Rule B.", "active": True}])
    _post_comment(client, doc, "general", "two")
    _wait_for_sent(bridge, 2)

    assert "Rule B." in bridge.sent[1][1]


def test_0056_removed_instructions_are_announced_once(client, doc, make_daemon):
    _put_instructions(client, doc, [{"name": "a", "text": "Rule A.", "active": True}])
    bridge = FakeBridge()
    make_daemon(HubClient(client), bridge).watch_doc(doc)
    _post_comment(client, doc, "general", "one")
    _wait_for_sent(bridge, 1)

    _put_instructions(client, doc, [])
    _post_comment(client, doc, "general", "two")
    _wait_for_sent(bridge, 2)

    assert "removed" in bridge.sent[1][1]


def test_0056_slash_command_is_verbatim_and_the_block_waits_for_the_next_comment(client, doc, make_daemon):
    _put_instructions(client, doc, [{"name": "a", "text": "Rule A.", "active": True}])
    bridge = FakeBridge()
    make_daemon(HubClient(client), bridge).watch_doc(doc)

    _post_comment(client, doc, "general", "/clear")
    _wait_for_sent(bridge, 1)
    _post_comment(client, doc, "general", "next")
    _wait_for_sent(bridge, 2)

    assert bridge.sent[0][1] == "/clear"
    assert "Rule A." in bridge.sent[1][1]
    assert bridge.sent[1][1].endswith("next")


def test_0056_block_goes_again_after_a_crashed_send_and_restart(client, doc, make_daemon):
    _put_instructions(client, doc, [{"name": "a", "text": "Rule A.", "active": True}])
    bridge = FakeBridge()
    bridge.crash_next.add(doc)
    make_daemon(HubClient(client), bridge).watch_doc(doc)

    _post_comment(client, doc, "general", "one")
    _wait_until(lambda: doc in bridge._paused)
    _post_comment(client, doc, "general", "please restart")
    _wait_until(lambda: doc not in bridge._paused)
    _post_comment(client, doc, "general", "two")
    _wait_for_sent(bridge, 1)

    assert "Rule A." in bridge.sent[0][1]
    assert bridge.sent[0][1].endswith("two")


def test_0056_comment_without_instructions_is_fed_verbatim(client, doc, make_daemon):
    bridge = FakeBridge()
    make_daemon(HubClient(client), bridge).watch_doc(doc)
    _post_comment(client, doc, "general", "plain")
    _wait_for_sent(bridge, 1)
    assert bridge.sent[0][1] == "plain"


OTHER_AGENT_ID = "someone-else"
HAND_OVER_NOTE = "Updated note for the fresh agent."


class _NoteBridge(FakeBridge):
    def __init__(self, note, posted_own_reply=False):
        super().__init__()
        self._note = note
        self._posted_own_reply = posted_own_reply

    def send(self, doc, text, section_id, comment_id, post_thinking=None):
        super().send(doc, text, section_id, comment_id, post_thinking)
        return BridgeReply(thinking="", text=self._note, posted_own_reply=self._posted_own_reply)


def _start_hand_over(client, doc, agent_id=AGENT_ID):
    response = client.post("/api/hand-over", json={"doc": doc, "agent_id": agent_id})
    assert response.status_code == 200
    return response.json()["id"]


def _state(client, doc):
    return client.get("/api/state", params={"doc": doc}).json()


def _general_reply_texts(client, doc):
    return [reply["text"] for reply in _section(client, doc, "general").get("replies", [])]


def test_0056_hand_over_request_is_answered_with_a_proposed_shared_note(client, doc, make_daemon):
    bridge = _NoteBridge(HAND_OVER_NOTE)
    make_daemon(HubClient(client), bridge).watch_doc(doc)

    hand_over_id = _start_hand_over(client, doc)

    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done")
    assert _state(client, doc)["pending_shared_note_proposal"]["text"] == HAND_OVER_NOTE
    assert bridge.comment_ids_sent == [hand_over_id]
    assert hand_over_id in bridge.sent[0][1]


def test_0056_open_hand_over_reads_the_narrow_route_not_the_whole_state(client, doc):
    requested_paths = []
    real_get = client.get

    def recording_get(path, **kwargs):
        requested_paths.append(path)
        return real_get(path, **kwargs)

    client.get = recording_get
    client.post("/api/listen", json={"doc": doc, "agent_id": AGENT_ID})
    hand_over_id = _start_hand_over(client, doc)

    current = HubClient(client).open_hand_over(doc)

    assert current is not None
    assert current["id"] == hand_over_id
    assert requested_paths == ["/api/hand-over"]


def test_0056_hand_over_turn_carries_the_owner_agent_instructions(client, doc, make_daemon):
    _put_instructions(client, doc, [{"name": "a", "text": "Rule A.", "active": True}])
    bridge = _NoteBridge(HAND_OVER_NOTE)
    make_daemon(HubClient(client), bridge).watch_doc(doc)

    hand_over_id = _start_hand_over(client, doc)

    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done")
    sent = bridge.sent[0][1]
    assert "<agent_instructions>" in sent
    assert "Rule A." in sent
    assert sent.index("Rule A.") < sent.index(hand_over_id)


def test_0056_hand_over_turn_without_owner_instructions_adds_no_block(client, doc, make_daemon):
    bridge = _NoteBridge(HAND_OVER_NOTE)
    make_daemon(HubClient(client), bridge).watch_doc(doc)

    hand_over_id = _start_hand_over(client, doc)

    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done")
    assert "<agent_instructions>" not in bridge.sent[0][1]
    assert hand_over_id in bridge.sent[0][1]


def test_0056_instructions_changed_after_the_hand_over_turn_reach_the_next_comment(client, doc, make_daemon):
    _put_instructions(client, doc, [{"name": "a", "text": "Rule A.", "active": True}])
    bridge = _NoteBridge(HAND_OVER_NOTE)
    make_daemon(HubClient(client), bridge).watch_doc(doc)
    _start_hand_over(client, doc)
    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done")

    _put_instructions(client, doc, [{"name": "b", "text": "Rule B.", "active": True}])
    _post_comment(client, doc, "general", "next")
    _wait_for_sent(bridge, 2)

    assert "Rule B." in bridge.sent[1][1]
    assert bridge.sent[1][1].endswith("next")


def test_0056_instructions_given_with_the_hand_over_turn_are_not_repeated_with_the_next_comment(client, doc, make_daemon):
    _put_instructions(client, doc, [{"name": "a", "text": "Rule A.", "active": True}])
    bridge = _NoteBridge(HAND_OVER_NOTE)
    make_daemon(HubClient(client), bridge).watch_doc(doc)
    _start_hand_over(client, doc)
    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done")

    _post_comment(client, doc, "general", "next")
    _wait_for_sent(bridge, 2)

    assert bridge.sent[1][1] == "next"


def test_0056_hand_over_request_for_another_agent_is_ignored_without_error(client, doc, make_daemon):
    bridge = _NoteBridge(HAND_OVER_NOTE)
    make_daemon(HubClient(client), bridge).watch_doc(doc)
    client.post("/api/listen", json={"doc": doc, "agent_id": OTHER_AGENT_ID})

    _start_hand_over(client, doc, OTHER_AGENT_ID)
    _post_comment(client, doc, "general", "after")

    _wait_for_sent(bridge, 1)
    assert [sent[1] for sent in bridge.sent] == ["after"]
    assert _state(client, doc)["hand_over"]["status"] == "pending"
    assert "pending_shared_note_proposal" not in _state(client, doc)


def test_0056_crashed_bridge_answers_the_hand_over_and_reports_the_failure(client, doc, make_daemon):
    bridge = FakeBridge()
    bridge.crash_next.add(doc)
    make_daemon(HubClient(client), bridge).watch_doc(doc)

    _start_hand_over(client, doc)

    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done")
    assert "pending_shared_note_proposal" not in _state(client, doc)
    assert any("could not produce a shared note" in text for text in _general_reply_texts(client, doc))


def test_0056_empty_note_answers_the_hand_over_and_reports_the_failure(client, doc, make_daemon):
    make_daemon(HubClient(client), _NoteBridge("  ")).watch_doc(doc)

    _start_hand_over(client, doc)

    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done")
    assert "pending_shared_note_proposal" not in _state(client, doc)
    assert any("empty note" in text for text in _general_reply_texts(client, doc))


def test_0056_paused_doc_answers_the_hand_over_without_feeding_the_bridge(client, doc, make_daemon):
    bridge = FakeBridge()
    bridge.crash_next.add(doc)
    make_daemon(HubClient(client), bridge).watch_doc(doc)
    _post_comment(client, doc, "general", "crash now")
    _wait_until(lambda: doc in bridge._paused)

    _start_hand_over(client, doc)

    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done")
    assert bridge.sent == []
    assert any("is paused" in text for text in _general_reply_texts(client, doc))


def test_0056_refused_proposal_still_answers_the_hand_over(client, doc, make_daemon):
    class _ProposalRefusingHubClient(HubClient):
        def propose_shared_note(self, doc, text):
            raise RuntimeError("hub refused")

    make_daemon(_ProposalRefusingHubClient(client), _NoteBridge(HAND_OVER_NOTE)).watch_doc(doc)

    _start_hand_over(client, doc)

    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done")
    assert any("hub refused" in text for text in _general_reply_texts(client, doc))


def test_0056_failed_hub_state_read_answers_the_hand_over_and_names_the_reason(client, doc, make_daemon):
    class _StateReadFailingHubClient(HubClient):
        def open_hand_over(self, doc):
            raise RuntimeError("state unreachable")

    bridge = _NoteBridge(HAND_OVER_NOTE)
    make_daemon(_StateReadFailingHubClient(client), bridge).watch_doc(doc)

    _start_hand_over(client, doc)

    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done", timeout=LOADED_MACHINE_WAIT_SECONDS)
    _wait_until(lambda: _general_reply_texts(client, doc) != [], timeout=LOADED_MACHINE_WAIT_SECONDS)
    assert bridge.sent == []
    assert "pending_shared_note_proposal" not in _state(client, doc)
    replies = _general_reply_texts(client, doc)
    assert any("(the bridge could not read the hub state to check the request)" in text for text in replies)
    assert not any("state unreachable" in text for text in replies)


def test_0056_replayed_done_hand_over_with_failing_state_read_posts_no_reply(client, doc, make_daemon):
    class _StateReadFailingHubClient(HubClient):
        def open_hand_over(self, doc):
            raise RuntimeError("state unreachable")

    client.post("/api/listen", json={"doc": doc, "agent_id": AGENT_ID})
    hand_over_id = _start_hand_over(client, doc)
    client.post("/api/hand-over/answer", json={"doc": doc, "hand_over_id": hand_over_id, "agent_id": AGENT_ID})
    bridge = _NoteBridge(HAND_OVER_NOTE)
    make_daemon(_StateReadFailingHubClient(client), bridge).watch_doc(doc)
    _post_comment(client, doc, "general", "sentinel")
    _wait_for_sent(bridge, 1)
    _wait_until(lambda: _general_reply_texts(client, doc) != [])

    assert not any("hub state" in text for text in _general_reply_texts(client, doc))


def test_0056_own_reply_during_hand_over_is_a_failure_with_no_proposal(client, doc, make_daemon):
    make_daemon(HubClient(client), _NoteBridge("Posted.", posted_own_reply=True)).watch_doc(doc)

    _start_hand_over(client, doc)

    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done")
    assert "pending_shared_note_proposal" not in _state(client, doc)
    assert any("posted its own reply" in text for text in _general_reply_texts(client, doc))


def test_0056_answered_hand_over_is_not_handled_again_after_a_cursor_replay(client, doc, make_daemon):
    bridge = _NoteBridge(HAND_OVER_NOTE)
    first = make_daemon(HubClient(client), bridge)
    first.watch_doc(doc)
    _start_hand_over(client, doc)
    _wait_until(lambda: _state(client, doc)["hand_over"]["status"] == "done")
    first.stop_all()

    second = make_daemon(HubClient(client), bridge)
    second.watch_doc(doc)
    _post_comment(client, doc, "general", "after")

    _wait_for_sent(bridge, 2)
    assert [sent[1] for sent in bridge.sent][1:] == ["after"]
