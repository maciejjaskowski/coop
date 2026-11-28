"""ADR 0003: version is a single whole-doc counter.
ADR 0004: a plain edit bumps it by 1; the two-write comment-reaction protocol
bumps it by 2 overall.

server.py never performs these writes itself -- state.json is written only by
Claude Code (see ADR 0001). These tests simulate the agent's own writes
directly, the same way the smoke test (test_two_write_smoke.py) does.
"""

from interactive_docs.models import CommentEntry, ReplyEntry
from interactive_docs.storage import _load_doc_state, _write_doc_state


def test_plain_edit_bumps_version_by_exactly_one(doc, data_dir):
    state = _load_doc_state(doc)
    start_version = state.version

    state.sections[0].html = "<p>edited</p>"
    state.version += 1
    _write_doc_state(doc, state)

    reloaded = _load_doc_state(doc)
    assert reloaded.version == start_version + 1


def test_two_write_comment_reaction_bumps_version_by_exactly_two(doc, data_dir):
    state = _load_doc_state(doc)
    start_version = state.version

    # Write 1 (ADR 0004 step 1): land the comment into the target's own
    # comments array, before deciding how to react at all.
    state.sections[0].comments.append(CommentEntry(text="hello"))
    state.version += 1
    _write_doc_state(doc, state)
    assert _load_doc_state(doc).version == start_version + 1

    # Write 2 (ADR 0004 step 2): the reaction -- a reply.
    state = _load_doc_state(doc)
    state.sections[0].replies.append(ReplyEntry(text="reply"))
    state.version += 1
    _write_doc_state(doc, state)

    reloaded = _load_doc_state(doc)
    assert reloaded.version == start_version + 2
