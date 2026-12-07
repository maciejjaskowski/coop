import html

HOSTILE_TITLE = '<img src=x onerror="window.__pwn_title=1">'
AMPERSAND_QUOTES_TITLE = 'Tom & "Jerry" \'s <plan>'


def test_hostile_title_is_escaped_in_served_page(page_for):
    page = page_for(HOSTILE_TITLE)
    assert "<img src=x" not in page
    assert page.count(html.escape(HOSTILE_TITLE)) == 3


def test_normal_title_with_ampersand_and_quotes_is_escaped_once(page_for, title_h1_class):
    page = page_for(AMPERSAND_QUOTES_TITLE)
    escaped = html.escape(AMPERSAND_QUOTES_TITLE)
    assert f"<title>{escaped}</title>" in page
    assert f'<h1 class="{title_h1_class}">{escaped}</h1>' in page
    assert "&amp;amp;" not in page
