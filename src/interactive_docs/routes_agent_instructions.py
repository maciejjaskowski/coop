"""GET/PUT /api/agent-instructions (ADR 0056): the owner edits the variants of
a doc's agent instructions, the agent reads the active one. A change appends
an `agent_instructions_changed` control line to comments.jsonl so a watching
agent reads again. `GET /api/instructions` (ADR 0022) is a different endpoint
and stays as it is.
"""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from interactive_docs import agent_instructions

router = APIRouter()


def _checked_doc(doc: str | None) -> JSONResponse | None:
    if doc is None or doc == "":
        return JSONResponse(status_code=400, content={"error": "agent-instructions needs doc"})
    try:
        exists = agent_instructions.doc_exists(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if not exists:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    return None


@router.get("/api/agent-instructions")
def get_agent_instructions(doc: str = ""):
    refusal = _checked_doc(doc)
    if refusal is not None:
        return refusal
    return agent_instructions.view(agent_instructions.read(doc))


@router.put("/api/agent-instructions")
def put_agent_instructions(body: agent_instructions.PutAgentInstructionsRequest):
    refusal = _checked_doc(body.doc)
    if refusal is not None or body.doc is None:
        return refusal
    if body.variants is None:
        return JSONResponse(status_code=400, content={"error": "agent-instructions needs variants"})
    if not agent_instructions.has_unique_ids(body.variants):
        return JSONResponse(status_code=400, content={"error": "variant ids must be unique"})
    if not agent_instructions.has_valid_active_count(body.variants):
        return JSONResponse(status_code=400, content={"error": "exactly one variant must be active"})
    changed = agent_instructions.save_and_report_change(body.doc, body.variants)
    result = agent_instructions.view(agent_instructions.read(body.doc))
    return {"ok": True, "changed": changed, **result}
