"""ADR superseding 0007: every line appended to comments.jsonl (a normal
comment, a `tag_request` control line, or a `stop_listening` control line) is
tagged with `template_version` -- parsed fresh from _template/doc.html's own
header marker comment at the moment the line is written, not cached/copied at
import time. Named `template_version`, deliberately distinct from
state.json's own top-level `version` field (per-doc content/edit version).
"""

import json
import re

from interactive_docs import storage

TEMPLATE_SOURCE = storage.TEMPLATE_DIR.joinpath("doc.html").read_text(encoding="utf-8")
CURRENT_TEMPLATE_VERSION = int(
    re.search(r"interactive-doc template version:\s*(\d+)", TEMPLATE_SOURCE).group(1)
)


def _last_jsonl_line(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    return json.loads(lines[-1])


def test_comment_line_carries_current_template_version(client, doc, data_dir):
    response = client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "hi"})
    assert response.status_code == 200

    line = _last_jsonl_line(data_dir / doc / "comments.jsonl")
    assert line["template_version"] == CURRENT_TEMPLATE_VERSION


def test_tag_request_line_carries_current_template_version(client, doc, data_dir):
    response = client.post(
        "/api/tags", json={"doc": doc, "section_id": "general", "tags": ["done"]}
    )
    assert response.status_code == 200

    line = _last_jsonl_line(data_dir / doc / "comments.jsonl")
    assert line["type"] == "tag_request"
    assert line["template_version"] == CURRENT_TEMPLATE_VERSION


def test_stop_listening_line_carries_current_template_version(client, doc, data_dir):
    client.post("/api/listen", json={"doc": doc, "agent_id": "agent-1"})

    response = client.post("/api/listeners/clear", json={"doc": doc, "agent_id": "agent-1"})
    assert response.status_code == 200

    line = _last_jsonl_line(data_dir / doc / "comments.jsonl")
    assert line["type"] == "stop_listening"
    assert line["template_version"] == CURRENT_TEMPLATE_VERSION


def test_template_version_reflects_a_live_edit_to_the_template(client, doc, data_dir, tmp_path, monkeypatch):
    patched_template_dir = tmp_path / "_template"
    patched_template_dir.mkdir()
    patched = re.sub(
        r"interactive-doc template version:\s*\d+",
        "interactive-doc template version: 999",
        TEMPLATE_SOURCE,
        count=1,
    )
    (patched_template_dir / "doc.html").write_text(patched, encoding="utf-8")
    monkeypatch.setattr(storage, "TEMPLATE_DIR", patched_template_dir)

    response = client.post("/api/comment", json={"doc": doc, "section_id": "general", "text": "hi"})
    assert response.status_code == 200

    line = _last_jsonl_line(data_dir / doc / "comments.jsonl")
    assert line["template_version"] == 999
