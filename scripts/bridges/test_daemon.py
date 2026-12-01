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

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # scripts/

from interactive_docs import storage  # noqa: E402
from interactive_docs.app import app  # noqa: E402

from bridges.base import Bridge, BridgeCrashed, BridgeReply  # noqa: E402
from bridges.daemon import PiBridgeDaemon  # noqa: E402
from bridges.hub_client import HubClient  # noqa: E402

AGENT_ID = "pi-rpc-bridge"
TEST_POLL_INTERVAL_SECONDS = 0.02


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

    def send(self, doc, text, section_id):
        if doc in self.crash_next:
            self.crash_next.discard(doc)
            self._paused.add(doc)
            raise BridgeCrashed("boom")
        self.sent.append((doc, text, section_id))
        thinking = self.thinking_next.pop(doc, "")
        return BridgeReply(thinking=thinking, text=f"reply:{text}")

    def restart(self, doc):
        self._paused.discard(doc)

    def is_paused(self, doc):
        return doc in self._paused


@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    return tmp_path


@pytest.fixture
def client(data_dir):
    return TestClient(app)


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
    # _group_dir uses storage._safe_name, not storage._slugify, for that one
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


class _SlowForOneDocBridge(Bridge):
    """Replies instantly for every doc except `slow_doc`, where `send()`
    sleeps for `delay` seconds first -- this is what actually blocked every
    other doc in production (one real `pi` reply took ~10 minutes) before
    each doc got its own worker thread."""

    def __init__(self, slow_doc: str, delay: float):
        self._slow_doc = slow_doc
        self._delay = delay
        self.slow_send_returned = threading.Event()
        self._paused: set[str] = set()

    def send(self, doc, text, section_id):
        if doc == self._slow_doc:
            time.sleep(self._delay)
            self.slow_send_returned.set()
        return BridgeReply(thinking="", text=f"reply:{text}")

    def restart(self, doc):
        self._paused.discard(doc)

    def is_paused(self, doc):
        return doc in self._paused


def test_a_slow_docs_pi_reply_does_not_block_another_docs_reply(client, data_dir, make_daemon):
    # The actual production incident this proves can't happen again: one
    # doc's pi reply taking a long time (here, 0.3s standing in for the
    # ~10-minute real case) must not delay another, unrelated doc's own
    # reply -- each doc now has its own worker thread instead of sharing one
    # inline poll loop.
    resp_slow = client.post("/api/docs", json={"title": "Slow Doc"})
    doc_slow = resp_slow.json()["slug"]
    resp_fast = client.post("/api/docs", json={"title": "Fast Doc"})
    doc_fast = resp_fast.json()["slug"]

    bridge = _SlowForOneDocBridge(slow_doc=doc_slow, delay=0.3)
    daemon = make_daemon(HubClient(client), bridge)
    daemon.watch_doc(doc_slow)
    daemon.watch_doc(doc_fast)

    _post_comment(client, doc_slow, "general", "slow one")
    _post_comment(client, doc_fast, "general", "fast one")

    def _fast_doc_replied():
        general = _section(client, doc_fast, "general")
        return any(r["text"] == "reply:fast one" for r in general["replies"])

    _wait_until(_fast_doc_replied, timeout=bridge._delay * 0.8)
    # The fast doc's reply landed while the slow doc's send() call was still
    # sleeping -- proof the two docs' worker threads ran concurrently
    # instead of the fast doc waiting behind the slow one in a shared loop.
    assert not bridge.slow_send_returned.is_set()
