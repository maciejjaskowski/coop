from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADR = (ROOT / "adr/0057-owner-request-marker-for-owner-only-endpoints.md").read_text()
HARDEN = (ROOT / "tasks/todo/harden-owner-only-endpoints.md").read_text()


def test_adr_lists_hand_over_request_as_owner_only():
    context = ADR.split("## Options considered")[0]
    decision = ADR.split("## Decision (proposed)")[1].split("## Consequences")[0]
    assert "`POST /api/hand-over`" in context
    assert "`POST /api/hand-over` call it" in decision


def test_adr_excludes_hand_over_answer():
    lines = [line for line in ADR.splitlines() if "/api/hand-over/answer" in line]
    assert lines
    for line in lines:
        assert "not owner-only" in line or "does not call it" in line


def test_adr_counts_four_endpoints():
    assert "all three" not in ADR
    assert "all four endpoints" in ADR


def test_adr_stays_proposed():
    assert "Status: Proposed" in ADR.splitlines()


def test_harden_task_matches_adr():
    assert "POST /api/hand-over" in HARDEN
    assert "hand-over/answer` is not owner-only" in HARDEN
