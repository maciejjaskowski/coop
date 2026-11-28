"""ADR 0022: GET /api/instructions proxies SKILL.md live from disk, not a
copy baked into server.py -- content-type is markdown, and the response
always matches whatever SKILL.md currently contains.
"""

from pathlib import Path

SKILL_PATH = Path(__file__).resolve().parent.parent / "SKILL.md"


def test_instructions_returns_skill_md_content_verbatim(client):
    response = client.get("/api/instructions")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")
    assert response.text == SKILL_PATH.read_text(encoding="utf-8")
