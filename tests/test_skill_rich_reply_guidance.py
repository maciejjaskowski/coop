"""ADR 0022: SKILL.md, served live by GET /api/instructions, carries the
rules for keeping Decisions/Open questions current and for answering with a
visual. ADR 0030 / 0048 / 0033: a scripted fake agent that follows those rules
through the real endpoints ends with those sections present, and the
awaiting-input flag set then cleared.
"""

from interactive_docs.storage import load_doc_state

DECISIONS_TITLE = "Decisions"
OPEN_QUESTIONS_TITLE = "Open questions"


def test_instructions_carry_structure_and_visual_rules(client):
    text = client.get("/api/instructions").text

    assert f'"{DECISIONS_TITLE}"' in text
    assert f'"{OPEN_QUESTIONS_TITLE}"' in text
    assert "awaiting_user_input" in text
    assert "PUT /api/section/html" in text
    assert "More than 3 numbers" in text
    assert "more than 4 steps" in text
    assert "mermaid" in text and "iframe" in text and "SVG" in text


def sections_by_title(doc):
    return {section.title: section for section in load_doc_state(doc).sections}


def follow_skill_after_a_decision(client, doc):
    open_id = client.post("/api/section", json={"doc": doc, "title": OPEN_QUESTIONS_TITLE}).json()["id"]
    client.put(
        "/api/section/html",
        json={"doc": doc, "section_id": open_id, "html": "<ul><li>Which database?</li></ul>"},
    )
    client.post(
        "/api/reply",
        json={
            "doc": doc,
            "section_id": "general",
            "text": "Which database?",
            "awaiting_user_input": {"active": True, "note": "Which database?"},
        },
    )
    client.post("/api/awaiting/clear", json={"doc": doc, "section_id": "general"})
    decisions_id = client.post("/api/section", json={"doc": doc, "title": DECISIONS_TITLE}).json()["id"]
    client.put(
        "/api/section/html",
        json={"doc": doc, "section_id": decisions_id, "html": "<ul><li>Use Postgres</li></ul>"},
    )
    client.put("/api/section/html", json={"doc": doc, "section_id": open_id, "html": "<ul></ul>"})


def test_fake_agent_following_skill_leaves_decisions_and_open_questions(client, doc, data_dir):
    follow_skill_after_a_decision(client, doc)

    sections = sections_by_title(doc)
    assert "Use Postgres" in sections[DECISIONS_TITLE].html
    assert "Which database?" not in sections[OPEN_QUESTIONS_TITLE].html
    assert "Which database?" in sections[OPEN_QUESTIONS_TITLE].history[0].html


def test_awaiting_input_is_set_with_reply_then_cleared(client, doc, data_dir):
    client.post(
        "/api/reply",
        json={
            "doc": doc,
            "section_id": "general",
            "text": "Need your call",
            "awaiting_user_input": {"active": True, "note": "Pick one"},
        },
    )
    assert load_doc_state(doc).sections[0].awaiting_user_input.active is True

    client.post("/api/awaiting/clear", json={"doc": doc, "section_id": "general"})

    assert load_doc_state(doc).sections[0].awaiting_user_input is None
