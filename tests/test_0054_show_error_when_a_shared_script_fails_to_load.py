import re

from interactive_docs import messages, storage

PAGES = (
    storage.CODE_DIR / "index.html",
    storage.CODE_DIR / "archive.html",
    storage.TEMPLATE_DIR / "doc.html",
)
ERROR_KEYS = ("page.shared_script_failed", "page.shared_script_reload")
LANGUAGES = ("en", "pl")
FAILURE_HANDLER = ".catch(reportSharedScriptFailure)"
ALERT_MARKUP = 'role="alert"'
CATALOGS_OPEN = "const MESSAGE_CATALOGS = {"
MAIN_SCRIPT_OPEN_TAG = '<script type="text/plain" id="page-main-script">'
DOC_CATALOG_ENTRY = r'^\s+"{key}": "[^"]+",$'


def test_each_loader_reports_a_failed_shared_script():
    for page in PAGES:
        source = page.read_text(encoding="utf-8")
        assert FAILURE_HANDLER in source, page.name
        assert ALERT_MARKUP in source, page.name
        for key in ERROR_KEYS:
            assert f'data-i18n-text="{key}"' in source, page.name


def test_server_catalogs_hold_the_error_keys_in_both_languages():
    catalogs = messages.load_catalogs()
    for language in LANGUAGES:
        for key in ERROR_KEYS:
            assert catalogs[language][key].strip() != ""


def test_doc_template_catalogs_hold_the_error_keys_in_both_languages():
    source = (storage.TEMPLATE_DIR / "doc.html").read_text(encoding="utf-8")
    for key in ERROR_KEYS:
        assert len(re.findall(DOC_CATALOG_ENTRY.format(key=re.escape(key)), source, re.M)) == len(LANGUAGES)


def test_doc_template_catalogs_are_defined_before_the_page_main_script():
    source = (storage.TEMPLATE_DIR / "doc.html").read_text(encoding="utf-8")
    assert source.count(CATALOGS_OPEN) == 1
    assert source.index(CATALOGS_OPEN) < source.index(MAIN_SCRIPT_OPEN_TAG)
