import pytest
from fastapi.testclient import TestClient

from interactive_docs import storage
from interactive_docs.app import app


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
