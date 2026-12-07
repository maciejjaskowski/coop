from __future__ import annotations

import json
from functools import cache

from interactive_docs import storage

BASE_LANGUAGE = "en"
CATALOG_DIR_NAME = "messages"
CATALOG_FILE_SUFFIX = ".json"
CATALOGS_PLACEHOLDER = "{{MESSAGE_CATALOGS}}"
HTML_TAG_OPEN = "<"
HTML_TAG_OPEN_ESCAPED = "\\u003c"
LANGUAGE_TAG_SEPARATOR = "-"


@cache
def load_catalogs() -> dict[str, dict[str, str]]:
    catalog_dir = storage.TEMPLATE_DIR / CATALOG_DIR_NAME
    return {
        path.stem: json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(catalog_dir.glob(f"*{CATALOG_FILE_SUFFIX}"))
    }


def supported_language(language_tag: str | None) -> str | None:
    primary = (language_tag or "").lower().split(LANGUAGE_TAG_SEPARATOR)[0]
    return primary if primary in load_catalogs() else None


def translate(key: str, language_tag: str | None = None) -> str:
    catalogs = load_catalogs()
    language = supported_language(language_tag) or BASE_LANGUAGE
    for candidate in (language, BASE_LANGUAGE):
        if key in catalogs[candidate]:
            return catalogs[candidate][key]
    return key


def render_catalogs_into(page_html: str) -> str:
    catalogs_json = json.dumps(load_catalogs(), ensure_ascii=False)
    return page_html.replace(CATALOGS_PLACEHOLDER, catalogs_json.replace(HTML_TAG_OPEN, HTML_TAG_OPEN_ESCAPED))
