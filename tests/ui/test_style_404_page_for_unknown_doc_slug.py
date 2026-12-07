import pytest

pytestmark = pytest.mark.ui

MIN_TOUCH_TARGET_PX = 44
PHONE_VIEWPORT = {"width": 375, "height": 800}
BACK_LINK = "a[href='/']"


@pytest.fixture
def viewport():
    return PHONE_VIEWPORT


def test_back_link_is_a_touch_sized_target(hub, page):
    page.goto(f"{hub.url}/no-such-doc/doc.html")
    box = page.locator(BACK_LINK).bounding_box()
    assert box["height"] >= MIN_TOUCH_TARGET_PX
