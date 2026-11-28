"""The one smoke test allowed to touch both the comment-POST path and the
state-poll path in the same test (see agents/TESTING.md "Separation").

Drives the real two-write flow end to end, per ADR 0001 and ADR 0004:
  1. POST a comment (lands in comments.jsonl, the browser-owned channel).
  2. Simulate Claude Code noticing it and landing it into state.json
     (ADR 0004 write 1) -- confirm the next poll (GET /api/state) reflects it.
  3. Simulate the second state.json write, the agent's reaction (ADR 0004
     write 2) -- confirm the next poll reflects that too.

server.py itself never merges comments.jsonl into state.json (that's Claude
Code's job, done via direct file edits -- see ADR 0001), so steps 2 and 3
stand in for the agent the same way TESTING.md's wording describes.
"""

from interactive_docs.models import CommentEntry, ReplyEntry
from interactive_docs.storage import _load_doc_state, _write_doc_state


def test_two_write_comment_reaction_flow(client, doc, data_dir):
    comment_response = client.post(
        "/api/comment", json={"doc": doc, "section_id": "general", "text": "please review"}
    )
    assert comment_response.status_code == 200

    comments_file = data_dir / doc / "comments.jsonl"
    posted = comments_file.read_text(encoding="utf-8").splitlines()
    assert len(posted) == 1

    # Write 1: Claude Code lands the comment into state.json.
    state = _load_doc_state(doc)
    version_before = state.version
    state.sections[0].comments.append(CommentEntry(text="please review"))
    state.version += 1
    _write_doc_state(doc, state)

    poll_one = client.get("/api/state", params={"doc": doc}).json()
    assert poll_one["version"] == version_before + 1
    assert poll_one["sections"][0]["comments"][-1]["text"] == "please review"

    # Write 2: Claude Code's reaction.
    state = _load_doc_state(doc)
    state.sections[0].replies.append(ReplyEntry(text="Looks good."))
    state.version += 1
    _write_doc_state(doc, state)

    poll_two = client.get("/api/state", params={"doc": doc}).json()
    assert poll_two["version"] == version_before + 2
    assert poll_two["sections"][0]["replies"][-1]["text"] == "Looks good."
