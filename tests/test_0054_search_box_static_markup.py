"""ADR 0054: the search box takes its placeholder and aria-label from the message catalog, never from literals in the static markup."""

import re

from test_0054_catalog_keys import TEMPLATE, catalog_keys

SEARCH_BOX_TAG = re.compile(r'<input id="thread-search-input"[^>]*>')
LITERAL_TEXT_ATTRIBUTE = re.compile(r'(?<![-\w])(?:placeholder|aria-label)=')
CATALOG_BOUND_ATTRIBUTES = ('data-i18n-placeholder="search.placeholder"', 'data-i18n-aria-label="search.label"')
SEARCH_KEYS = {"search.placeholder", "search.label"}


def search_box_markup():
    return SEARCH_BOX_TAG.search(TEMPLATE.read_text(encoding="utf-8")).group(0)


def test_search_box_markup_has_no_literal_placeholder_or_aria_label():
    assert LITERAL_TEXT_ATTRIBUTE.findall(search_box_markup()) == []


def test_search_box_markup_binds_placeholder_and_aria_label_to_catalog_keys():
    markup = search_box_markup()
    assert all(attribute in markup for attribute in CATALOG_BOUND_ATTRIBUTES)


def test_english_catalog_holds_the_search_box_keys():
    assert SEARCH_KEYS <= catalog_keys(TEMPLATE.read_text(encoding="utf-8"), "en")
