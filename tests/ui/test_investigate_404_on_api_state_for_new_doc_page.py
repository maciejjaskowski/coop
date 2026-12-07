import pytest
from fastapi.testclient import TestClient

from interactive_docs import storage
from interactive_docs.app import app

pytestmark = pytest.mark.ui

FAILED_RESPONSE_FLOOR = 400
POLL_CYCLES_WAIT_MS = 3000
SYMLINK_NAME = "data-link"
REAL_DIR_NAME = "data-real"


def test_new_doc_page_logs_no_failed_response_and_no_console_error_over_a_poll_cycle(page, hub, tmp_path, monkeypatch):
    real_dir = tmp_path / REAL_DIR_NAME
    real_dir.mkdir()
    link = tmp_path / SYMLINK_NAME
    link.symlink_to(real_dir, target_is_directory=True)
    monkeypatch.setattr(storage, "DATA_DIR", link)
    slug = TestClient(app).post("/api/docs", json={"title": "Fresh Doc"}).json()["slug"]
    failed_responses = []
    console_errors = []
    page.on(
        "response",
        lambda response: failed_responses.append(response.url) if response.status >= FAILED_RESPONSE_FLOOR else None,
    )
    page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)

    page.goto(f"{hub.url}/{slug}/doc.html", wait_until="load")
    page.wait_for_timeout(POLL_CYCLES_WAIT_MS)

    assert failed_responses == []
    assert console_errors == []
