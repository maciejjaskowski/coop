"""ADR 0017 (amendment: no time limit for sent): the passages that describe a sent comment are wrapped like their neighbours."""

import re

import pytest

from interactive_docs import storage

MAX_MARKDOWN_LINE_LENGTH = 85
MAX_TEMPLATE_HISTORY_LINE_LENGTH = 100
NEXT_ENTRY_MARKERS = re.compile(r"^\s*(- |v\d+ )")
MISSING_PREFIX = "no line starts with this reworded prefix"
PASSAGES = [
    ("CONTEXT.md", "**Optimistic (pending) echo**:", MAX_MARKDOWN_LINE_LENGTH),
    ("agents/ui-inventory.md", "- No time limit for `sent`", MAX_MARKDOWN_LINE_LENGTH),
    ("adr/0017-optimistic-client-side-echo.md", "- A comment with Send status `sent` stays `sent`", MAX_MARKDOWN_LINE_LENGTH),
    ("_template/doc.html", "     v102 (task remove-sent-stale-time-limit", MAX_TEMPLATE_HISTORY_LINE_LENGTH),
]


def passage_lines(relative_path, first_line_start):
    lines = (storage.CODE_DIR / relative_path).read_text(encoding="utf-8").splitlines()
    start = next((index for index, line in enumerate(lines) if line.startswith(first_line_start)), None)
    if start is None:
        pytest.fail(f"first-line prefix {first_line_start!r} not found in {relative_path}")
    passage = [lines[start]]
    for line in lines[start + 1 :]:
        if not line.strip() or NEXT_ENTRY_MARKERS.match(line):
            break
        passage.append(line)
    return passage


@pytest.mark.parametrize(("relative_path", "first_line_start", "max_length"), PASSAGES)
def test_adr_0017_sent_comment_passage_has_no_overlong_line(relative_path, first_line_start, max_length):
    overlong = [line for line in passage_lines(relative_path, first_line_start) if len(line) > max_length]

    assert overlong == []


def test_adr_0017_missing_first_line_prefix_fails_naming_the_prefix_and_the_file():
    with pytest.raises(pytest.fail.Exception) as failure:
        passage_lines("CONTEXT.md", MISSING_PREFIX)

    assert MISSING_PREFIX in str(failure.value)
    assert "CONTEXT.md" in str(failure.value)
