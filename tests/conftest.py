import pytest
from fastapi.testclient import TestClient

from interactive_docs import storage
from interactive_docs.app import app

TITLE_H1_CLASS = "min-w-0 break-words text-xl font-bold"


@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    """Points storage.DATA_DIR at a fresh tmp dir, per ADR 0014 (real files on disk)."""
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    return tmp_path


@pytest.fixture
def client(data_dir):
    return TestClient(app)


@pytest.fixture
def doc(client):
    """Creates a doc through the real API, returns its slug."""
    response = client.post("/api/docs", json={"title": "Test Doc"})
    assert response.status_code == 200
    return response.json()["slug"]


@pytest.fixture
def title_h1_class():
    return TITLE_H1_CLASS


@pytest.fixture
def page_for(client):
    def render(title):
        created = client.post("/api/docs", json={"title": title})
        assert created.is_success, created.text
        slug = created.json()["slug"]
        return client.get(f"/{slug}/doc.html").text

    return render
