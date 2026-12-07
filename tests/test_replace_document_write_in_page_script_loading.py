import re

from interactive_docs import storage

PAGE_SCRIPT_ROUTES = {
    storage.CODE_DIR / "index.html": ["/_template/page-messages.js", "/_template/escape-html.js", "/_template/sensitive-memory-store-name.js"],
    storage.CODE_DIR / "archive.html": ["/_template/page-messages.js", "/_template/escape-html.js"],
    storage.TEMPLATE_DIR / "doc.html": ["/_template/vendor/purify.min.js", "/_template/escape-html.js", "/_template/sensitive-memory-store-name.js"],
}
DOCUMENT_WRITE = re.compile(r"document\s*\.\s*write")
LOADER_CALL = re.compile(r"loadSharedScripts\((\[[^\]]*\])\)\.then\(runPageMainScript\)")
LOADER_BLOCK = re.compile(r"const PAGE_MAIN_SCRIPT_ID = .*?\n</script>", re.S)
SCRIPT_SRC_ASSIGNMENT = re.compile(r"\.src\s*=\s*([^;]+);")
PREFIXED_ROUTE_URL = "PATH_PREFIX + route"
MAIN_SCRIPT_OPEN_TAG = '<script type="text/plain" id="page-main-script">'


def test_no_page_writes_scripts_with_document_write():
    offenders = [page.name for page in PAGE_SCRIPT_ROUTES if DOCUMENT_WRITE.search(page.read_text(encoding="utf-8"))]
    assert offenders == []


def test_each_page_loads_its_shared_scripts_in_order_before_the_main_script():
    for page, routes in PAGE_SCRIPT_ROUTES.items():
        source = page.read_text(encoding="utf-8")
        call = LOADER_CALL.search(source)
        assert call is not None, page.name
        assert re.findall(r'"([^"]+)"', call.group(1)) == routes
        assert source.count(MAIN_SCRIPT_OPEN_TAG) == 1
        assert source.index(MAIN_SCRIPT_OPEN_TAG) < call.start()


def test_loader_keeps_script_order_with_async_false():
    for page in PAGE_SCRIPT_ROUTES:
        assert "script.async = false;" in page.read_text(encoding="utf-8")


def loader_block(page):
    block = LOADER_BLOCK.search(page.read_text(encoding="utf-8"))
    assert block is not None, page.name
    return block.group(0)


def test_the_three_page_loaders_are_textually_identical():
    blocks = {page.name: loader_block(page) for page in PAGE_SCRIPT_ROUTES}
    assert len(set(blocks.values())) == 1, blocks.keys()


def test_every_loader_script_url_carries_path_prefix():
    for page in PAGE_SCRIPT_ROUTES:
        assignments = [value.strip() for value in SCRIPT_SRC_ASSIGNMENT.findall(loader_block(page))]
        assert assignments == [PREFIXED_ROUTE_URL], page.name
