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
"""
import os
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # scripts/

from interactive_docs import storage  # noqa: E402
from interactive_docs.app import app  # noqa: E402

from bridges.base import Bridge, BridgeCrashed  # noqa: E402
from bridges.daemon import PiBridgeDaemon  # noqa: E402
from bridges.hub_client import HubClient  # noqa: E402

AGENT_ID = "pi-rpc-bridge"


class FakeBridge(Bridge):
    """A controllable stand-in for PiRpcBridge -- this suite is about the
    daemon's own landing/feeding/reply/pause orchestration, not pi's real
    subprocess wire protocol."""

    def __init__(self):
        self.sent: list[tuple[str, str]] = []
        self.crash_next: set[str] = set()
        self._paused: set[str] = set()

    def send(self, doc, text):
        if doc in self.crash_next:
            self.crash_next.discard(doc)
            self._paused.add(doc)
            raise BridgeCrashed("boom")
        self.sent.append((doc, text))
        return f"reply:{text}"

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


def test_comment_is_landed_and_reply_posted_verbatim(client, doc):
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)
    daemon.watch_doc(doc)

    _post_comment(client, doc, "general", "hello pi")
    daemon.poll_once()

    assert bridge.sent == [(doc, "hello pi")]  # fed verbatim, no interpretation
    general = _section(client, doc, "general")
    assert any(c["text"] == "hello pi" for c in general["comments"])  # landed, ADR 0035
    assert any(r["text"] == "reply:hello pi" for r in general["replies"])  # replied, ADR 0028


def test_crash_lands_the_comment_but_pauses_and_flags_the_doc(client, doc):
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)
    daemon.watch_doc(doc)
    bridge.crash_next.add(doc)

    _post_comment(client, doc, "general", "trigger crash")
    daemon.poll_once()

    assert daemon._docs[doc].paused
    general = _section(client, doc, "general")
    assert any(c["text"] == "trigger crash" for c in general["comments"])
    assert any("crashed" in r["text"] for r in general["replies"])


def test_crash_on_one_doc_does_not_stop_other_docs_from_being_served(client, data_dir):
    # The actual regression this proves can't happen again: a doc whose
    # underlying process fails to start even (e.g. the configured pi command
    # isn't found on PATH) must only pause that one doc -- not raise out of
    # poll_once()/run_forever() and take down every other doc this same
    # daemon process is serving.
    resp_a = client.post("/api/docs", json={"title": "Doc A"})
    doc_a = resp_a.json()["slug"]
    resp_b = client.post("/api/docs", json={"title": "Doc B"})
    doc_b = resp_b.json()["slug"]

    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)
    daemon.watch_doc(doc_a)
    daemon.watch_doc(doc_b)
    bridge.crash_next.add(doc_a)

    _post_comment(client, doc_a, "general", "trigger crash")
    _post_comment(client, doc_b, "general", "hello from doc b")
    daemon.poll_once()  # must not raise -- both docs are polled in one cycle

    assert daemon._docs[doc_a].paused
    assert not daemon._docs[doc_b].paused
    assert bridge.sent == [(doc_b, "hello from doc b")]  # doc b still fed normally
    general_b = _section(client, doc_b, "general")
    assert any(r["text"] == "reply:hello from doc b" for r in general_b["replies"])

    # doc b keeps working on later polls too, undisturbed by doc a's pause.
    _post_comment(client, doc_b, "general", "still alive")
    daemon.poll_once()
    assert bridge.sent == [(doc_b, "hello from doc b"), (doc_b, "still alive")]


def test_hub_land_failure_on_one_doc_does_not_stop_other_docs_from_being_served(client, data_dir):
    # The regression this proves can't happen again: self._hub.land()
    # raising (e.g. httpx.HTTPStatusError from a 404 on POST
    # /api/comment/land, as actually happened in prod) must stay scoped to
    # that one doc's line -- not propagate out of poll_once()/run_forever()
    # and kill the daemon for every other doc.
    resp_a = client.post("/api/docs", json={"title": "Doc A"})
    doc_a = resp_a.json()["slug"]
    resp_b = client.post("/api/docs", json={"title": "Doc B"})
    doc_b = resp_b.json()["slug"]

    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)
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
    daemon.poll_once()  # must not raise -- both docs are polled in one cycle

    assert bridge.sent == [(doc_b, "hello from doc b")]  # doc b still fed normally
    general_b = _section(client, doc_b, "general")
    assert any(r["text"] == "reply:hello from doc b" for r in general_b["replies"])

    # doc b keeps working on later polls too, undisturbed by doc a's failure.
    _post_comment(client, doc_b, "general", "still alive")
    daemon.poll_once()
    assert bridge.sent == [(doc_b, "hello from doc b"), (doc_b, "still alive")]


def test_paused_doc_lands_but_does_not_feed_until_restart_comment(client, doc):
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)
    daemon.watch_doc(doc)
    bridge.crash_next.add(doc)
    _post_comment(client, doc, "general", "trigger crash")
    daemon.poll_once()
    assert daemon._docs[doc].paused

    _post_comment(client, doc, "general", "ignored while paused")
    daemon.poll_once()
    assert bridge.sent == []  # never fed to the bridge while paused
    general = _section(client, doc, "general")
    assert any(c["text"] == "ignored while paused" for c in general["comments"])  # still landed

    _post_comment(client, doc, "general", "please restart now")
    daemon.poll_once()
    assert not daemon._docs[doc].paused
    general = _section(client, doc, "general")
    assert any("restarted" in r["text"] for r in general["replies"])
    assert bridge.sent == []  # the restart trigger itself is not fed to pi


def test_group_watch_picks_up_docs_added_after_watch_starts(client, data_dir):
    client.post("/api/docs", json={"title": "Doc 1", "group": "team-docs"})
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)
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


def test_stop_listening_for_our_agent_id_drops_the_watch(client, doc):
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)
    daemon.watch_doc(doc)

    client.post("/api/listeners/clear", json={"doc": doc, "agent_id": AGENT_ID})
    daemon.poll_once()
    assert doc not in daemon._docs


def test_stale_since_id_recovers_by_catching_up_from_scratch(client, doc):
    bridge = FakeBridge()
    daemon = PiBridgeDaemon(HubClient(client), bridge, agent_id=AGENT_ID)
    daemon.watch_doc(doc)

    daemon._docs[doc].since_id = "does-not-exist"
    _post_comment(client, doc, "general", "hi")
    daemon.poll_once()

    assert bridge.sent == [(doc, "hi")]
