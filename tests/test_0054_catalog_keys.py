"""ADR 0054: the catalogs of _template/doc.html hold the same keys, and every key the template uses exists."""

import re
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "_template" / "doc.html"
LANGUAGES = ("en", "pl")
CATALOG_BLOCK = r"\n  {language}: \{{\n(.*?)\n  \}},\n"
CATALOG_KEY = re.compile(r'^\s+"([^"]+)":', re.M)
KEY_SHAPE = r'"([a-zA-Z_]+(?:\.[a-zA-Z_]+)+)"'
T_CALL_ARGUMENTS = re.compile(r'\b(?:(?:t|tHtml|tHtmlParams|showStatus)\(|UNSENT_NOTE_KEY = )([^()]{0,160})')
DATA_ATTRIBUTE_KEY = re.compile(r'data-i18n-(?:text|title|aria-label|placeholder)"?[=,]\s*"([^"]+)"')
DYNAMIC_KEY_PREFIX = "column.width_"
UNUSED_ALLOWED_KEYS = {"language.name.en", "language.name.pl"}
LABEL_KEY = re.compile(r'(?:labelKey|\bkey): "([a-z_]+(?:\.[a-z_]+)+)"')


def catalog_keys(source, language):
    block = re.search(CATALOG_BLOCK.format(language=language), source, re.S).group(1)
    return set(CATALOG_KEY.findall(block))


def used_keys(source):
    keys = set(DATA_ATTRIBUTE_KEY.findall(source)) | set(LABEL_KEY.findall(source))
    for arguments in T_CALL_ARGUMENTS.findall(source):
        keys.update(re.findall(KEY_SHAPE, arguments))
    return keys


def test_catalogs_have_equal_key_sets():
    source = TEMPLATE.read_text(encoding="utf-8")
    english, polish = (catalog_keys(source, language) for language in LANGUAGES)
    assert english == polish


def test_every_used_key_is_in_the_english_catalog():
    source = TEMPLATE.read_text(encoding="utf-8")
    english = catalog_keys(source, "en")
    assert used_keys(source) - english == set()


def test_every_catalog_key_is_used():
    source = TEMPLATE.read_text(encoding="utf-8")
    english = catalog_keys(source, "en")
    unused = {key for key in english - used_keys(source) if key not in UNUSED_ALLOWED_KEYS and not key.startswith(DYNAMIC_KEY_PREFIX)}
    assert unused == set()


def test_offline_banner_tasks_and_status_keys_exist_in_both_catalogs():
    source = TEMPLATE.read_text(encoding="utf-8")
    required = {
        "offline.unreachable", "offline.send_failed", "offline.unsent_saved", "offline.unsent_memory_only",
        "tasks.summary", "tasks.status.new", "tasks.status.in_progress", "tasks.status.review", "tasks.status.done",
        "status.connecting", "status.live", "status.disconnected",
    }
    for language in LANGUAGES:
        assert required - catalog_keys(source, language) == set()
