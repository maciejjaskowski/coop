"""The thread purpose convention: the first non-heading line of the shared
note is the purpose. The agent skill (GET /api/instructions) and
agents/coop-api.md state it with the same wording."""

from pathlib import Path

RULE = (
    "The first non-heading line of the shared note is the thread's purpose: "
    "one plain sentence that says what the thread is for, with no markdown in it."
)
COOP_API = Path(__file__).resolve().parent.parent / "agents" / "coop-api.md"


def test_instructions_state_the_purpose_convention(client):
    assert RULE in client.get("/api/instructions").text


def test_coop_api_states_the_same_purpose_convention():
    assert RULE in " ".join(COOP_API.read_text().split())
