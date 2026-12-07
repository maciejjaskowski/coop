"""ADR 0054: server-rendered pages and seed sections come from the message catalog."""

import copy
import json
import re

import pytest

from interactive_docs import messages, storage

LANGUAGES = ("en", "pl")
PAGE_PATHS = ("/", "/archive", "/no-such-doc/doc.html")
PAGE_SOURCES = ("index.html", "archive.html", "_template/not-found.html")
CATALOG_KEY = re.compile(r'"((?:index|archive|notfound|seed)\.[a-z_.]+)"')
DATA_ATTRIBUTE_KEY = re.compile(r'data-i18n-(?:text|title|placeholder)="([^"]+)"')
SEED_TITLE_KEYS = {"seed.general.title": "general", "seed.artifacts.title": "artifacts"}
UNKNOWN_KEY = "no.such.key"
HOSTILE_VALUES = ("</script><img src=x onerror=alert(1)>", "<!--<script>", "a </SCRIPT > b")
CATALOGS_BLOCK = re.compile(r"const MESSAGE_CATALOGS = (\{.*?\});</script>", re.S)
SCRIPT_OPEN_TAG = re.compile(r"<script\b", re.I)
SCRIPT_CLOSE_TAG = re.compile(r"</script\s*>", re.I)
IMAGE_TAG = re.compile(r"<img\b", re.I)
UNSUPPORTED_LANGUAGE = "de"
POLISH_TAG_WITH_REGION = "pl-PL"
CATALOG_PLACEHOLDER = "{{MESSAGE_CATALOGS}}"


@pytest.fixture(autouse=True)
def fresh_catalog_cache():
    messages.load_catalogs.cache_clear()
    yield
    messages.load_catalogs.cache_clear()


def seed_section_titles(client, language):
    slug = client.post("/api/docs", json={"title": f"Seed {language}", "language": language}).json()["slug"]
    sections = storage.load_doc_state(slug).sections
    return {section.id: section.title for section in sections}


def test_catalogs_have_equal_key_sets():
    catalogs = messages.load_catalogs()
    assert set(catalogs) == set(LANGUAGES)
    assert set(catalogs["en"]) == set(catalogs["pl"])


def test_every_key_used_by_a_server_rendered_page_is_in_the_english_catalog():
    english = messages.load_catalogs()["en"]
    used = set()
    for relative_path in PAGE_SOURCES:
        source = (storage.CODE_DIR / relative_path).read_text(encoding="utf-8")
        used |= set(DATA_ATTRIBUTE_KEY.findall(source)) | set(CATALOG_KEY.findall(source))
    assert used - set(english) == set()


@pytest.mark.parametrize("path", PAGE_PATHS)
def test_server_rendered_page_carries_both_catalogs_with_no_placeholder_left(client, path):
    page = client.get(path).text
    assert CATALOG_PLACEHOLDER not in page
    catalogs = json.loads(CATALOGS_BLOCK.search(page).group(1))
    assert catalogs == messages.load_catalogs()


def test_polish_catalog_translates_the_not_found_page_texts():
    catalogs = messages.load_catalogs()
    assert catalogs["pl"]["notfound.heading"] != catalogs["en"]["notfound.heading"]
    assert messages.translate("notfound.heading", "pl") == catalogs["pl"]["notfound.heading"]
    assert messages.translate("notfound.heading", "en") == catalogs["en"]["notfound.heading"]


def test_region_tag_resolves_to_its_language():
    assert messages.supported_language(POLISH_TAG_WITH_REGION) == "pl"


def test_unsupported_language_falls_back_to_english():
    english = messages.load_catalogs()["en"]
    assert messages.translate("notfound.heading", UNSUPPORTED_LANGUAGE) == english["notfound.heading"]
    assert messages.translate("notfound.heading", None) == english["notfound.heading"]


def test_key_missing_in_a_language_falls_back_to_english(monkeypatch):
    catalogs = copy.deepcopy(messages.load_catalogs())
    del catalogs["pl"]["notfound.heading"]
    monkeypatch.setattr(messages, "load_catalogs", lambda: catalogs)
    assert messages.translate("notfound.heading", "pl") == catalogs["en"]["notfound.heading"]


def test_key_missing_everywhere_is_returned_as_the_key():
    assert messages.translate(UNKNOWN_KEY, "pl") == UNKNOWN_KEY


@pytest.mark.parametrize("language", LANGUAGES)
def test_new_doc_seed_sections_use_the_requested_language(client, language):
    titles = seed_section_titles(client, language)
    catalog = messages.load_catalogs()[language]
    assert {section_id: catalog[key] for key, section_id in SEED_TITLE_KEYS.items()}.items() <= titles.items()


def test_new_doc_without_language_gets_english_seed_sections(client):
    slug = client.post("/api/docs", json={"title": "No language"}).json()["slug"]
    sections = {section.id: section for section in storage.load_doc_state(slug).sections}
    english = messages.load_catalogs()["en"]
    assert sections["general"].title == english["seed.general.title"]
    assert sections["general"].html == english["seed.general.html"]
    assert sections["artifacts"].html == english["seed.artifacts.html"]


def test_new_doc_in_polish_seeds_polish_section_html(client):
    slug = client.post("/api/docs", json={"title": "Polski", "language": "pl"}).json()["slug"]
    sections = {section.id: section for section in storage.load_doc_state(slug).sections}
    polish = messages.load_catalogs()["pl"]
    assert sections["general"].html == polish["seed.general.html"]
    assert sections["artifacts"].html == polish["seed.artifacts.html"]


@pytest.mark.parametrize("hostile_value", HOSTILE_VALUES)
def test_hostile_catalog_value_stays_data_in_the_rendered_page(monkeypatch, hostile_value):
    catalogs = messages.load_catalogs()
    hostile_catalogs = {language: {**catalog, "notfound.heading": hostile_value} for language, catalog in catalogs.items()}
    monkeypatch.setattr(messages, "load_catalogs", lambda: hostile_catalogs)
    template = (storage.TEMPLATE_DIR / "not-found.html").read_text(encoding="utf-8")
    page = messages.render_catalogs_into(template)
    assert len(SCRIPT_OPEN_TAG.findall(page)) == len(SCRIPT_CLOSE_TAG.findall(page))
    assert not IMAGE_TAG.search(page)
    assert "<!--" not in page
    assert json.loads(CATALOGS_BLOCK.search(page).group(1))["en"]["notfound.heading"] == hostile_value
