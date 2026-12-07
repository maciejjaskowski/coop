"""ADR 0054: _template/doc.html holds no user-visible literal outside the message catalogs."""

import re
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "_template" / "doc.html"
HEADER_END = "-->"
CATALOGS_START = "const MESSAGE_CATALOGS = {"
CATALOGS_END = "const PLURAL_FALLBACK_CATEGORY"
CATALOGS_CLOSE = "</script>\n<script type=\"text/plain\" id=\"page-main-script\">"
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
JS_LINE_COMMENT = re.compile(r"^\s*//.*$", re.M)
TEMPLATE_PLACEHOLDER = re.compile(r"\{\{[^}]*\}\}")
INNERMOST_INTERPOLATION = re.compile(r"\$\{(?:[^${}]|\{[^{}]*\})*\}")
NESTED_TEMPLATE_LITERAL = re.compile(r"`([^`]*)`")
HTML_ENTITY = re.compile(r"&#?\w+;")
TEXT_NODE = re.compile(r"</?(?!script\b|style\b)[a-z][a-z0-9]*(?:\s[^<>]*)?>([^<>`]*)(?=<)")
LETTERS = re.compile(r"[A-Za-zÀ-ɏ]{2,}")
VISIBLE_ATTRIBUTE = re.compile(r"""(?<![\w-])(title|aria-label|placeholder|alt)=\\?["']([^"'>]*)["']""")
VISIBLE_PROPERTY_ASSIGNMENT = re.compile(
    r"""(?:\.(?:textContent|innerText|title|placeholder|ariaLabel|alt)\s*=|\b(?:alert|confirm|prompt)\(|setAttribute\(\s*["'](?:title|aria-label|placeholder|alt)["'],)\s*(["'`])([^"'`]*)\1"""
)
SCRIPT_SRC_TAG = re.compile(r"<script src=[^>]*></script>")
STYLE_BLOCK = re.compile(r"<style>.*?</style>", re.S)


def code_outside_catalogs():
    source = TEMPLATE.read_text(encoding="utf-8")
    body = source.split(HEADER_END, 1)[1]
    before_catalogs = body.split(CATALOGS_START, 1)[0]
    after_catalogs = body.split(CATALOGS_END, 1)[1]
    return before_catalogs + after_catalogs


def nested_markup(interpolation):
    return "".join(NESTED_TEMPLATE_LITERAL.findall(interpolation.group(0)))


def unwrap_interpolations(code):
    unwrapped = INNERMOST_INTERPOLATION.sub(nested_markup, code)
    return code if unwrapped == code else unwrap_interpolations(unwrapped)


def scannable(code):
    code = HTML_COMMENT.sub("", code)
    code = STYLE_BLOCK.sub("", code)
    code = SCRIPT_SRC_TAG.sub("", code)
    code = unwrap_interpolations(code)
    return JS_LINE_COMMENT.sub("", code)


def visible_text(fragment):
    fragment = TEMPLATE_PLACEHOLDER.sub("", fragment)
    return HTML_ENTITY.sub("", fragment)


def hard_coded_text_nodes(code):
    return [text.strip() for text in TEXT_NODE.findall(scannable(code)) if LETTERS.search(visible_text(text))]


def hard_coded_attributes(code):
    return [
        f"{name}={value}"
        for name, value in VISIBLE_ATTRIBUTE.findall(scannable(code))
        if LETTERS.search(visible_text(value))
    ]


def hard_coded_property_assignments(code):
    return [value for _, value in VISIBLE_PROPERTY_ASSIGNMENT.findall(scannable(code)) if LETTERS.search(visible_text(value))]


def test_no_markup_text_node_is_a_literal_adr_0054():
    assert hard_coded_text_nodes(code_outside_catalogs()) == []


def test_no_title_aria_label_placeholder_or_alt_attribute_is_a_literal_adr_0054():
    assert hard_coded_attributes(code_outside_catalogs()) == []


def test_no_displayed_property_or_dialog_text_is_a_literal_adr_0054():
    assert hard_coded_property_assignments(code_outside_catalogs()) == []


def test_the_scan_finds_a_literal_text_node_adr_0054():
    assert hard_coded_text_nodes('<button class="x">Save</button>') == ["Save"]


def test_the_scan_ignores_catalog_calls_placeholders_and_entities_adr_0054():
    markup = '<span>${t("a.b")}</span><h1>{{DOC_TITLE}}</h1><span>&times;</span>'
    assert hard_coded_text_nodes(markup) == []


def test_the_scan_finds_a_literal_attribute_adr_0054():
    assert hard_coded_attributes('<input placeholder="Search">') == ["placeholder=Search"]


def test_the_scan_finds_a_literal_assigned_to_a_displayed_property_adr_0054():
    assert hard_coded_property_assignments('node.textContent = "Done";') == ["Done"]
    assert hard_coded_property_assignments('confirm("Delete?")') == ["Delete?"]


def test_the_scan_finds_a_literal_in_a_nested_conditional_markup_adr_0054():
    markup = '`${ok ? `<button>${t("a.b")}</button><b>Promote</b>` : ""}`'
    assert hard_coded_text_nodes(markup) == ["Promote"]


def test_the_scan_ignores_a_nested_conditional_markup_with_catalog_calls_adr_0054():
    markup = '`${ok ? `<button>${tHtml("a.b")}</button>` : ""}`'
    assert hard_coded_text_nodes(markup) == []
