import shutil

import pytest
from fastapi.testclient import TestClient

from interactive_docs import storage
from interactive_docs.app import app

SYMLINK_NAME = "data-link"
REAL_DIR_NAME = "data-real"
UNKNOWN_SLUG = "no-such-doc"
ESCAPE_SLUG = "escape"
OUTSIDE_DIR_NAME = "outside-dir"
OUTSIDE_FILE_NAME = "outside-file.txt"
STATE_FILE_NAME = "state.json"


@pytest.fixture
def symlinked_data_dir(tmp_path, monkeypatch):
    real_dir = tmp_path / REAL_DIR_NAME
    real_dir.mkdir()
    link = tmp_path / SYMLINK_NAME
    link.symlink_to(real_dir, target_is_directory=True)
    monkeypatch.setattr(storage, "DATA_DIR", link)
    return link


def test_state_of_a_new_doc_is_served_when_the_data_dir_is_a_symlink(symlinked_data_dir):
    client = TestClient(app)
    slug = client.post("/api/docs", json={"title": "Symlinked Data"}).json()["slug"]

    response = client.get("/api/state", params={"doc": slug})

    assert response.status_code == 200
    assert response.json()["sections"] != []


def test_doc_asset_is_served_when_the_data_dir_is_a_symlink(symlinked_data_dir):
    client = TestClient(app)
    slug = client.post("/api/docs", json={"title": "Symlinked Asset"}).json()["slug"]
    (symlinked_data_dir / slug / "note.txt").write_text("hello", encoding="utf-8")

    assert client.get(f"/{slug}/note.txt").text == "hello"


def test_state_of_an_unknown_doc_is_still_404(symlinked_data_dir):
    assert TestClient(app).get("/api/state", params={"doc": UNKNOWN_SLUG}).status_code == 404


def test_state_of_a_doc_whose_dir_links_outside_the_data_dir_is_404(symlinked_data_dir, tmp_path):
    client = TestClient(app)
    slug = client.post("/api/docs", json={"title": "Real Doc"}).json()["slug"]
    outside = tmp_path / OUTSIDE_DIR_NAME
    outside.mkdir()
    shutil.copy(symlinked_data_dir / slug / STATE_FILE_NAME, outside / STATE_FILE_NAME)
    (symlinked_data_dir / ESCAPE_SLUG).symlink_to(outside, target_is_directory=True)

    assert client.get("/api/state", params={"doc": ESCAPE_SLUG}).status_code == 404


def test_asset_that_links_outside_the_data_dir_is_404(symlinked_data_dir, tmp_path):
    outside_file = tmp_path / OUTSIDE_FILE_NAME
    outside_file.write_text("secret", encoding="utf-8")
    (symlinked_data_dir / ESCAPE_SLUG).symlink_to(outside_file)

    assert TestClient(app).get(f"/{ESCAPE_SLUG}").status_code == 404
