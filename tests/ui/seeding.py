from fastapi.testclient import TestClient

from interactive_docs.app import app

COMMENT_BOX = "textarea[placeholder^='Comment here']"
VISIBLE_COMMENT_BOX = f"{COMMENT_BOX}:visible"


def paragraph_of(title):
    return f"<p>{title}</p>"


def seed_doc(doc_title, section_titles, section_html=paragraph_of, shared_note=None):
    api = TestClient(app)
    slug = api.post("/api/docs", json={"title": doc_title}).json()["slug"]
    for title in section_titles:
        api.post("/api/section", json={"doc": slug, "title": title, "html": section_html(title)})
    if shared_note is not None:
        api.put("/api/shared-note", json={"doc": slug, "text": shared_note})
    return slug
