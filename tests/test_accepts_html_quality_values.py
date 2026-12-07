import pytest

from interactive_docs.routes_docs import accepts_html

HTML_RANGE = "text/html"


@pytest.mark.parametrize(
    ("accept_header", "expected"),
    [
        (HTML_RANGE, True),
        (f"{HTML_RANGE};q=1", True),
        (f"{HTML_RANGE};q=0.5", True),
        (f"{HTML_RANGE};q=0", False),
        (f"{HTML_RANGE};q=0.0", False),
        (f"{HTML_RANGE};q=", True),
        (f"{HTML_RANGE};q=abc", True),
        (f"{HTML_RANGE};q=inf", False),
        (f"{HTML_RANGE};q=-inf", False),
        (f"{HTML_RANGE};q=nan", False),
        (f"{HTML_RANGE};q=-1", False),
        (f"{HTML_RANGE};q=2", True),
        (f"{HTML_RANGE};Q=0", False),
        (f"{HTML_RANGE} ; q = 0", False),
        ("*/*", False),
        ("text/*", False),
        (f"*/*, {HTML_RANGE};q=0", False),
        (f"application/json, {HTML_RANGE};q=0.1", True),
        ("", False),
    ],
)
def test_accepts_html_by_quality_value(accept_header, expected):
    assert accepts_html(accept_header) is expected
