"""ADR 0054: times and numbers of _template/doc.html go through Intl with the catalog language.

The deny-list scan cannot see hand-made digit grouping. The UI tests in
tests/ui/test_0054_locale_aware_formatting.py cover that gap. The NumberFormat scan below
covers `Intl.NumberFormat("en", ...)`.
"""

import re
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "_template" / "doc.html"
HEADER_MARKER = "interactive-doc template version:"
HEADER_END = '<meta charset="UTF-8">'
LOCALE_BLIND_CALLS = [".toLocaleString(", ".toFixed(", ".padStart(", "toLocaleDateString", "toLocaleTimeString"]
NUMBER_FORMAT_CALL = "Intl.NumberFormat("
CATALOG_LANGUAGE_ARGUMENT = "catalogLanguage()"
BARE_MINUTES_PER_DAY = re.compile(r"24\s*\*\s*60|60\s*\*\s*24|\b1440\b")
COMMENT_TIME_CALL = "formatCommentTime("
COMMENT_TIME_DEFINITION = "function formatCommentTime("
EXPECTED_COMMENT_TIME_CALLS = 2


def code_without_header():
    return TEMPLATE.read_text(encoding="utf-8").rsplit(HEADER_END, 1)[1]


def test_the_template_has_a_single_header_end_marker_adr_0054():
    assert TEMPLATE.read_text(encoding="utf-8").count(HEADER_END) == 1


def test_the_scanned_code_excludes_the_whole_version_header_adr_0054():
    assert HEADER_MARKER not in code_without_header()
    assert HEADER_MARKER in TEMPLATE.read_text(encoding="utf-8")


def test_no_locale_blind_number_or_time_call_stays_in_the_code_adr_0054():
    code = code_without_header()
    assert [call for call in LOCALE_BLIND_CALLS if call in code] == []


def test_every_number_format_gets_the_catalog_language_adr_0054():
    calls = balanced_call_texts(code_without_header(), NUMBER_FORMAT_CALL)
    assert calls
    assert [call for call in calls if not call.startswith(NUMBER_FORMAT_CALL + CATALOG_LANGUAGE_ARGUMENT)] == []


def test_relative_time_label_has_no_bare_minutes_per_day_product_adr_0054():
    assert BARE_MINUTES_PER_DAY.search(code_without_header()) is None


def balanced_call_texts(code, opening):
    texts = []
    start = code.find(opening)
    while start != -1:
        depth = 0
        for end in range(start + len(opening) - 1, len(code)):
            depth += {"(": 1, ")": -1}.get(code[end], 0)
            if depth == 0:
                break
        texts.append(code[start : end + 1])
        start = code.find(opening, end)
    return texts


def comment_time_calls():
    code = code_without_header().replace(COMMENT_TIME_DEFINITION, "")
    return balanced_call_texts(code, COMMENT_TIME_CALL)


def test_every_comment_time_call_gets_the_catalog_language_adr_0054():
    calls = comment_time_calls()
    assert len(calls) == EXPECTED_COMMENT_TIME_CALLS
    assert [call for call in calls if "catalogLanguage()" not in call or "uiLanguage()" in call] == []
