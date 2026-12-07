"""ADR 0054: status labels, errors, toasts and counts of _template/doc.html come from the catalog, not from literals."""

import re
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "_template" / "doc.html"
CATALOGS_START = "const MESSAGE_CATALOGS"
CATALOGS_END = "const PLURAL_FALLBACK_CATEGORY"
HEADER_END = "-->"
REMOVED_LITERALS = [
    "not sent, will retry",
    "retry now",
    "copy text",
    "sending…",
    "sent, but not read by the agent yet",
    "sent, waiting to be read",
    "agent received",
    "silent for",
    "just now",
    "}m ago`",
    "Search failed.",
    "Previous versions (",
    "zapisywanie…",
    "label: \"Agreed\"",
    "label: \"Not started\"",
    "was not saved. The section is as before.",
    "metrics collection error(s)",
    "only image uploads are supported",
    "upload failed",
    "Last saved ",
    "Never saved",
    "Changes from <b>",
    "\"Current\"",
    "`Version ",
    ">connecting…<",
]
PLURAL_KEYS = ["time.days_ago", "time.age_days", "metrics.errors_title"]


def code_outside_catalogs():
    source = TEMPLATE.read_text(encoding="utf-8")
    body = source.split(HEADER_END, 1)[1]
    code_before_catalogs = body.split(CATALOGS_START, 1)[0]
    code_after_catalogs = body.split(CATALOGS_END, 1)[1]
    return code_before_catalogs + code_after_catalogs


def test_no_removed_literal_stays_in_the_code_adr_0054():
    code = code_outside_catalogs()
    assert [literal for literal in REMOVED_LITERALS if literal in code] == []


def test_polish_plural_keys_have_all_four_categories_adr_0054():
    source = TEMPLATE.read_text(encoding="utf-8")
    polish = source.split("\n  pl: {\n", 1)[1]
    for key in PLURAL_KEYS:
        block = re.search(rf'"{re.escape(key)}": \{{(.*?)\}},', polish, re.S).group(1)
        assert {category for category in ("one", "few", "many", "other") if re.search(rf"\b{category}:", block)} == {
            "one", "few", "many", "other"
        }
