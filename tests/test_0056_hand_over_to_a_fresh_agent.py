"""ADR 0056: hand-over of a thread to a fresh agent, and the onboarding command."""

import json
from datetime import timedelta

import pytest
from pydantic import ValidationError

from interactive_docs import agent_instructions, hand_over, storage
from interactive_docs.models import ReplyEntry

AGENT_ID = "agent-old"
HAND_OVER_TYPE = "hand_over_request"
ANSWER_TYPE = "hand_over_answer"


def _listen(client, doc):
    client.post("/api/listen", json={"doc": doc, "agent_id": AGENT_ID})


def _request(client, doc):
    return client.post("/api/hand-over", json={"doc": doc, "agent_id": AGENT_ID})


def _answer(client, doc, hand_over_id):
    return client.post(
        "/api/hand-over/answer", json={"doc": doc, "hand_over_id": hand_over_id, "agent_id": AGENT_ID}
    )


def _state_hand_over(client, doc):
    return client.get(f"/api/state?doc={doc}").json().get("hand_over")


def _lines(data_dir, doc):
    return [json.loads(raw) for raw in (data_dir / doc / "comments.jsonl").read_text().splitlines()]


def test_adr_0056_hand_over_request_is_an_appended_control_line(client, doc, data_dir):
    _listen(client, doc)
    comments_file = data_dir / doc / "comments.jsonl"
    before = comments_file.read_bytes() if comments_file.exists() else b""

    response = _request(client, doc)

    assert response.status_code == 200
    after = comments_file.read_bytes()
    assert after.startswith(before)
    appended = json.loads(after[len(before):].decode().splitlines()[0])
    assert appended["type"] == HAND_OVER_TYPE
    assert appended["agent_id"] == AGENT_ID
    assert appended["id"] == response.json()["id"]
    assert "shared-note/propose" in appended["text"]


def test_adr_0056_hand_over_is_pending_until_the_agent_answers_then_done(client, doc, data_dir):
    _listen(client, doc)
    hand_over_id = _request(client, doc).json()["id"]
    assert _state_hand_over(client, doc)["status"] == hand_over.PENDING

    _answer(client, doc, hand_over_id)

    view = _state_hand_over(client, doc)
    assert view["status"] == hand_over.DONE
    assert view["agent_id"] == AGENT_ID
    assert [line["type"] for line in _lines(data_dir, doc)].count(HAND_OVER_TYPE) == 1


def test_adr_0056_hand_over_route_returns_the_open_request_and_null_without_one(client, doc):
    assert client.get(f"/api/hand-over?doc={doc}").json() == {"hand_over": None}
    _listen(client, doc)
    hand_over_id = _request(client, doc).json()["id"]

    body = client.get(f"/api/hand-over?doc={doc}").json()

    assert body == {"hand_over": _state_hand_over(client, doc)}
    assert body["hand_over"]["id"] == hand_over_id


def test_adr_0056_hand_over_route_does_not_mark_replies_read(client, doc):
    state = storage.load_doc_state(doc)
    state.sections[0].replies.append(ReplyEntry(id="reply-1", text="Looks good."))
    storage.write_doc_state(doc, state)

    client.get(f"/api/hand-over?doc={doc}")

    assert client.get(f"/api/state?doc={doc}").json()["_unread_reply_ids"] == ["reply-1"]


def test_adr_0056_hand_over_post_routes_refuse_a_bad_doc_slug_like_the_read_route(client):
    assert client.post("/api/hand-over", json={"doc": "../x", "agent_id": AGENT_ID}).status_code == 400
    assert _answer(client, "../x", "any-id").status_code == 400


def test_adr_0056_hand_over_route_refuses_a_missing_unknown_or_bad_doc(client):
    assert client.get("/api/hand-over").status_code == 400
    assert client.get("/api/hand-over?doc=no-such-doc").status_code == 404
    assert client.get("/api/hand-over?doc=..%2Fx").status_code == 400


def test_adr_0056_hand_over_times_out_after_the_configured_timeout(client, doc, monkeypatch):
    _listen(client, doc)
    _request(client, doc)
    later = storage.utc_now() + timedelta(seconds=storage.HAND_OVER_TIMEOUT_SECONDS + 1)
    monkeypatch.setattr(storage, "utc_now", lambda: later)

    assert _state_hand_over(client, doc)["status"] == hand_over.TIMED_OUT


def test_adr_0056_hand_over_timeout_is_five_minutes(client):
    assert storage.HAND_OVER_TIMEOUT_SECONDS == 300


def test_adr_0056_hand_over_view_ends_when_the_old_listener_is_cleared(client, doc):
    _listen(client, doc)
    _request(client, doc)

    client.post("/api/listeners/clear", json={"doc": doc, "agent_id": AGENT_ID})

    assert _state_hand_over(client, doc) is None


def test_adr_0056_hand_over_of_unknown_listener_is_refused(client, doc):
    assert _request(client, doc).status_code == 404


def test_adr_0056_hand_over_answer_for_unknown_request_is_refused(client, doc):
    _listen(client, doc)
    assert _answer(client, doc, "nope").status_code == 404


def test_adr_0056_answer_for_a_done_hand_over_is_refused_and_appends_no_line(client, doc, data_dir):
    _listen(client, doc)
    hand_over_id = _request(client, doc).json()["id"]
    _answer(client, doc, hand_over_id)
    lines_before = _lines(data_dir, doc)

    response = _answer(client, doc, hand_over_id)

    assert response.status_code == 409
    assert _lines(data_dir, doc) == lines_before


def test_adr_0056_answer_for_a_timed_out_hand_over_is_refused(client, doc, monkeypatch):
    _listen(client, doc)
    hand_over_id = _request(client, doc).json()["id"]
    monkeypatch.setattr(storage, "HAND_OVER_TIMEOUT_SECONDS", -1)

    response = _answer(client, doc, hand_over_id)

    assert response.status_code == 409


def test_adr_0056_second_hand_over_while_pending_reuses_the_request(client, doc, data_dir):
    _listen(client, doc)
    first = _request(client, doc).json()["id"]
    second = _request(client, doc).json()["id"]

    assert first == second
    assert [line["type"] for line in _lines(data_dir, doc)].count(HAND_OVER_TYPE) == 1


def test_adr_0056_onboarding_command_names_the_api_routes_for_the_thread(client, doc):
    command = client.get(f"/api/onboarding?doc={doc}").json()["command"]

    assert f"/api/agents.md" in command
    assert f"/api/instructions" in command
    assert doc in command
    assert "/api/listen" in command


def test_adr_0056_onboarding_command_tells_the_agent_to_read_the_agent_instructions(client, doc):
    command = client.get(f"/api/onboarding?doc={doc}").json()["command"]

    assert f"/api/agent-instructions?doc={doc}" in command
    assert agent_instructions.CONTROL_LINE_TYPE in command


def test_adr_0056_onboarding_command_for_unknown_doc_is_404(client):
    assert client.get("/api/onboarding?doc=nope").status_code == 404


PREFIX_HEADER = {"X-Forwarded-Prefix": "/coop"}


def test_adr_0056_onboarding_command_includes_the_forwarded_path_prefix(client, doc):
    command = client.get(f"/api/onboarding?doc={doc}", headers=PREFIX_HEADER).json()["command"]

    assert "/coop/api/instructions" in command
    assert f"/coop/{doc}/doc.html" in command
    assert "/coop/api/listen" in command
    assert f"/coop/api/state?doc={doc}" in command
    assert f"/coop/api/agent-instructions?doc={doc}" in command


def test_adr_0056_onboarding_command_without_a_prefix_header_is_unchanged(client, doc):
    command = client.get(f"/api/onboarding?doc={doc}").json()["command"]

    assert "/coop" not in command
    assert "//api" not in command.replace("://", "")


def test_adr_0056_agents_md_includes_the_forwarded_path_prefix(client):
    text = client.get("/api/agents.md", headers=PREFIX_HEADER).text

    assert "http://testserver/coop" in text


HOSTILE_PREFIXES = [
    "javascript:alert(1)",
    "../x",
    "/a/../b",
    "?q=1#f",
    "@evil.com",
    "/coop and more",
    "/coop\r\nX-Injected: 1",
    "http://evil.com",
    "/coop%0d%0a",
    '/"><img src=x>',
]


@pytest.mark.parametrize("hostile", HOSTILE_PREFIXES)
def test_adr_0056_onboarding_command_ignores_a_hostile_forwarded_prefix(client, doc, hostile):
    plain = client.get(f"/api/onboarding?doc={doc}").json()["command"]

    command = client.get(f"/api/onboarding?doc={doc}", headers={"X-Forwarded-Prefix": hostile}).json()["command"]

    assert command == plain


@pytest.mark.parametrize("repeated", ["//coop", "/coop//", "/coop///api"])
def test_adr_0056_onboarding_command_collapses_repeated_slashes_in_the_prefix(client, doc, repeated):
    command = client.get(f"/api/onboarding?doc={doc}", headers={"X-Forwarded-Prefix": repeated}).json()["command"]

    assert "//api" not in command.replace("://", "")
    assert "/coop/" in command


@pytest.mark.parametrize("hostile", HOSTILE_PREFIXES)
def test_adr_0056_agents_md_ignores_a_hostile_forwarded_prefix(client, hostile):
    plain = client.get("/api/agents.md").text

    assert client.get("/api/agents.md", headers={"X-Forwarded-Prefix": hostile}).text == plain


def test_adr_0056_agents_md_replaces_the_hardcoded_addresses_behind_a_prefix(client):
    text = client.get("/api/agents.md", headers=PREFIX_HEADER).text

    assert "127.0.0.1:7010" not in text
    assert "localhost:7010" not in text
    assert "http://testserver/coop" in text
    assert "testserver/coop" in text


def test_adr_0056_onboarding_command_ignores_a_prefix_over_the_length_cap(client, doc):
    plain = client.get(f"/api/onboarding?doc={doc}").json()["command"]
    cap = storage.PUBLIC_URL.max_prefix_length

    over = client.get(f"/api/onboarding?doc={doc}", headers={"X-Forwarded-Prefix": "/" + "a" * cap}).json()["command"]
    at_cap = client.get(f"/api/onboarding?doc={doc}", headers={"X-Forwarded-Prefix": "/" + "a" * (cap - 1)}).json()[
        "command"
    ]

    assert over == plain
    assert "a" * (cap - 1) in at_cap


def test_adr_0056_agents_md_ignores_a_prefix_over_the_length_cap(client):
    plain = client.get("/api/agents.md").text
    over = {"X-Forwarded-Prefix": "/" + "a" * storage.PUBLIC_URL.max_prefix_length}

    assert client.get("/api/agents.md", headers=over).text == plain


@pytest.mark.parametrize("value", ["0", "-1", "abc"])
def test_adr_0056_out_of_range_max_prefix_length_fails_at_config_load(monkeypatch, value):
    monkeypatch.setenv("INTERACTIVE_DOCS_PUBLIC_URL_MAX_PREFIX_LENGTH", value)

    with pytest.raises(ValidationError):
        storage.load_section(storage.CODE_DIR / "config.yaml", "public_url", storage.PublicUrlConfig)
