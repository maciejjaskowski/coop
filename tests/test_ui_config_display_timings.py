import json
import re
from pathlib import Path

import pytest
from pydantic import ValidationError

from interactive_docs import storage

UI_CONFIG_DECLARATION = re.compile(r"const UI_CONFIG = (\{.*?\});")
DEFAULT_UI_TIMINGS = {
    "poll_ms": 2500,
    "notes_poll_ms": 15000,
    "metrics_poll_ms": 300000,
    "tasks_poll_ms": 5000,
    "toc_clock_ms": 30000,
    "search_debounce_ms": 200,
    "search_highlight_ms": 3000,
    "resolve_save_error_visible_ms": 8000,
    "hand_over_copied_ms": 1500,
    "hand_over_confirm_ms": 5000,
    "list_poll_ms": 3000,
    "scroll_save_delay_ms": 200,
    "scroll_restore_delay_ms": 600,
}
OVERRIDDEN_TIMING_MS = 4321
REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = REPO_ROOT / "_template" / "doc.html"
HUB_PAGE_FILES = ["index.html", "archive.html"]
HUB_PAGE_ROUTES = ["/", "/index.html", "/archive", "/archive.html"]
OVERRIDDEN_LIST_POLL_MS = 7654
NUMERIC_TIMER_DELAY = re.compile(r"(?:setInterval|setTimeout)\([^;]*,\s*\d+\s*\)")
UI_CONFIG_KEY_USE = re.compile(r"UI_CONFIG\.([a-z_]+)")
BELOW_MINIMUM_TIMINGS = ["0", "-5"]


def _ui_yaml(overrides):
    values = {**DEFAULT_UI_TIMINGS, **overrides}
    return "ui:\n" + "".join(f"  {key}: {value}\n" for key, value in values.items())


def _injected_ui_config(client, doc):
    page = client.get(f"/{doc}/doc.html").text
    return json.loads(UI_CONFIG_DECLARATION.search(page).group(1))


def test_doc_page_injects_the_ui_config_values(client, doc):
    page = client.get(f"/{doc}/doc.html").text

    assert "{{UI_CONFIG}}" not in page
    assert _injected_ui_config(client, doc) == storage.UI.model_dump()


def test_ui_config_defaults_equal_the_former_js_constants():
    assert storage.UI.model_dump() == DEFAULT_UI_TIMINGS


@pytest.mark.parametrize("key", DEFAULT_UI_TIMINGS)
def test_ui_config_env_override_changes_a_value(tmp_path, monkeypatch, key):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(_ui_yaml({}), encoding="utf-8")
    monkeypatch.setenv(f"INTERACTIVE_DOCS_UI_{key.upper()}", str(OVERRIDDEN_TIMING_MS))

    config = storage.load_section(config_file, "ui", storage.UiConfig)

    assert config.model_dump() == {**DEFAULT_UI_TIMINGS, key: OVERRIDDEN_TIMING_MS}


def test_template_has_no_display_timing_constants_left(client, doc):
    page = client.get(f"/{doc}/doc.html").text

    assert not re.search(r"^const [A-Z_]+_MS = ", page, flags=re.M)


def _used_ui_config_keys(path):
    return set(UI_CONFIG_KEY_USE.findall(path.read_text(encoding="utf-8")))


def test_pages_use_exactly_the_ui_config_fields():
    page_paths = [TEMPLATE_PATH] + [REPO_ROOT / name for name in HUB_PAGE_FILES]
    used_keys = set().union(*(_used_ui_config_keys(path) for path in page_paths))

    assert used_keys == set(storage.UiConfig.model_fields)


@pytest.mark.parametrize("name", HUB_PAGE_FILES)
def test_hub_page_uses_only_ui_config_fields(name):
    assert _used_ui_config_keys(REPO_ROOT / name) <= set(storage.UiConfig.model_fields)


@pytest.mark.parametrize("route", HUB_PAGE_ROUTES)
def test_hub_page_injects_the_ui_config_values(client, route):
    page = client.get(route).text

    assert "{{UI_CONFIG}}" not in page
    assert json.loads(UI_CONFIG_DECLARATION.search(page).group(1)) == storage.UI.model_dump()


@pytest.mark.parametrize("route", HUB_PAGE_ROUTES)
def test_hub_page_injects_an_env_overridden_value(client, monkeypatch, route):
    monkeypatch.setattr(
        storage, "UI", storage.UI.model_copy(update={"list_poll_ms": OVERRIDDEN_LIST_POLL_MS})
    )

    page = client.get(route).text

    assert json.loads(UI_CONFIG_DECLARATION.search(page).group(1))["list_poll_ms"] == OVERRIDDEN_LIST_POLL_MS


@pytest.mark.parametrize("name", HUB_PAGE_FILES)
def test_hub_page_has_no_timer_delay_literal(name):
    source = (REPO_ROOT / name).read_text(encoding="utf-8")

    assert not NUMERIC_TIMER_DELAY.search(source)


@pytest.mark.parametrize("key", DEFAULT_UI_TIMINGS)
@pytest.mark.parametrize("value", BELOW_MINIMUM_TIMINGS)
def test_ui_config_rejects_a_timing_below_the_minimum_in_yaml(tmp_path, key, value):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(_ui_yaml({key: value}), encoding="utf-8")

    with pytest.raises(ValidationError):
        storage.load_section(config_file, "ui", storage.UiConfig)


@pytest.mark.parametrize("key", DEFAULT_UI_TIMINGS)
@pytest.mark.parametrize("value", BELOW_MINIMUM_TIMINGS)
def test_ui_config_rejects_a_timing_below_the_minimum_from_env(tmp_path, monkeypatch, key, value):
    config_file = tmp_path / "config.yaml"
    config_file.write_text(_ui_yaml({}), encoding="utf-8")
    monkeypatch.setenv(f"INTERACTIVE_DOCS_UI_{key.upper()}", value)

    with pytest.raises(ValidationError):
        storage.load_section(config_file, "ui", storage.UiConfig)
