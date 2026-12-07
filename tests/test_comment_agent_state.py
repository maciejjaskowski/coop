"""ADR 0028 amended by ADR 0049: a landed comment carries an agent_state
that only moves forward: received, working, answered.
"""

import json

from interactive_docs.storage import load_doc_state


def _landed_comment_id(client, doc, data_dir, text="please review"):
    client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": text})
    lines = (data_dir / doc / "comments.jsonl").read_text(encoding="utf-8").splitlines()
    comment_id = json.loads(lines[-1])["id"]
    client.post(
        "/api/comment/land", json={"doc": doc, "section_id": "general", "comment_id": comment_id}
    )
    return comment_id


def _comment(doc, comment_id):
    return next(c for c in load_doc_state(doc).sections[0].comments if c.id == comment_id)


def _reply(client, doc, **fields):
    return client.post("/api/reply", json={"doc": doc, "section_id": "general", **fields})


def test_landing_sets_received(client, doc, data_dir):
    comment_id = _landed_comment_id(client, doc, data_dir)
    comment = _comment(doc, comment_id)
    assert comment.agent_state == "received"
    assert comment.agent_state_ts is not None


def test_landing_twice_does_not_downgrade_a_later_state(client, doc, data_dir):
    comment_id = _landed_comment_id(client, doc, data_dir)
    _reply(client, doc, comment_id=comment_id, comment_state="working")
    client.post(
        "/api/comment/land", json={"doc": doc, "section_id": "general", "comment_id": comment_id}
    )
    assert _comment(doc, comment_id).agent_state == "working"


def test_working_without_text_is_valid_and_bumps_version(client, doc, data_dir):
    comment_id = _landed_comment_id(client, doc, data_dir)
    before = load_doc_state(doc).version
    response = _reply(client, doc, comment_id=comment_id, comment_state="working")
    assert response.status_code == 200
    assert response.json() == {"ok": True, "id": None}
    state = load_doc_state(doc)
    assert state.version == before + 1
    assert state.sections[0].replies == []
    assert _comment(doc, comment_id).agent_state == "working"


def test_comment_id_with_text_and_no_state_means_answered(client, doc, data_dir):
    comment_id = _landed_comment_id(client, doc, data_dir)
    response = _reply(client, doc, comment_id=comment_id, text="done")
    assert response.status_code == 200
    assert _comment(doc, comment_id).agent_state == "answered"
    assert load_doc_state(doc).sections[0].replies[0].text == "done"


def test_text_with_working_state_appends_reply_and_keeps_working(client, doc, data_dir):
    comment_id = _landed_comment_id(client, doc, data_dir)
    _reply(client, doc, comment_id=comment_id, comment_state="working", text="looking")
    assert _comment(doc, comment_id).agent_state == "working"
    assert len(load_doc_state(doc).sections[0].replies) == 1


def test_transitions_never_move_backward(client, doc, data_dir):
    comment_id = _landed_comment_id(client, doc, data_dir)
    _reply(client, doc, comment_id=comment_id, comment_state="working")
    _reply(client, doc, comment_id=comment_id, comment_state="answered")
    _reply(client, doc, comment_id=comment_id, comment_state="working")
    assert _comment(doc, comment_id).agent_state == "answered"


def test_full_sequence_received_working_answered(client, doc, data_dir):
    comment_id = _landed_comment_id(client, doc, data_dir)
    seen = [_comment(doc, comment_id).agent_state]
    _reply(client, doc, comment_id=comment_id, comment_state="working")
    seen.append(_comment(doc, comment_id).agent_state)
    _reply(client, doc, comment_id=comment_id, text="final")
    seen.append(_comment(doc, comment_id).agent_state)
    assert seen == ["received", "working", "answered"]


def test_unknown_comment_id_is_404_and_writes_nothing(client, doc, data_dir):
    before = load_doc_state(doc)
    response = _reply(client, doc, comment_id="nope", text="x")
    assert response.status_code == 404
    assert response.json() == {"error": "unknown comment_id"}
    after = load_doc_state(doc)
    assert after.version == before.version
    assert after.sections[0].replies == []


def test_comment_state_with_unknown_comment_id_and_no_text_is_404(client, doc, data_dir):
    response = _reply(client, doc, comment_id="nope", comment_state="working")
    assert response.status_code == 404
    assert response.json() == {"error": "unknown comment_id"}


def test_comment_id_alone_is_400(client, doc, data_dir):
    comment_id = _landed_comment_id(client, doc, data_dir)
    assert _reply(client, doc, comment_id=comment_id).status_code == 400


def test_comment_state_without_comment_id_is_400(client, doc):
    assert _reply(client, doc, comment_state="working").status_code == 400


def test_invalid_comment_state_is_400(client, doc, data_dir):
    comment_id = _landed_comment_id(client, doc, data_dir)
    assert _reply(client, doc, comment_id=comment_id, comment_state="received").status_code == 400


def test_reply_without_new_fields_leaves_comment_state_alone(client, doc, data_dir):
    comment_id = _landed_comment_id(client, doc, data_dir)
    assert _reply(client, doc, text="plain").status_code == 200
    assert _comment(doc, comment_id).agent_state == "received"


def test_state_endpoint_exposes_agent_state(client, doc, data_dir):
    comment_id = _landed_comment_id(client, doc, data_dir)
    _reply(client, doc, comment_id=comment_id, comment_state="working")
    sections = client.get("/api/state", params={"doc": doc}).json()["sections"]
    assert sections[0]["comments"][0]["agent_state"] == "working"
