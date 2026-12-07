from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from interactive_docs import agent_instructions, storage
from interactive_docs.models import (
    HandOverAnswerLine,
    HandOverAnswerRequest,
    HandOverRequestLine,
    HandOverStartRequest,
)
from interactive_docs.public_url import public_base_url

router = APIRouter()

PENDING = "pending"
DONE = "done"
TIMED_OUT = "timed_out"
REQUEST_TYPE = "hand_over_request"
ANSWER_TYPE = "hand_over_answer"
STOP_TYPE = "stop_listening"
REQUEST_TEXT = (
    "Hand-over: refresh the shared note for a fresh agent. POST /api/shared-note/propose with the "
    "updated note, then POST /api/hand-over/answer with doc, hand_over_id (this line's id) and your "
    "agent_id. Do not stop yourself: the owner stops you after reviewing the proposal."
)


def _latest_open_request(lines: list[dict[str, Any]]) -> dict[str, Any] | None:
    requests = [line for line in lines if line.get("type") == REQUEST_TYPE]
    if not requests:
        return None
    latest = requests[-1]
    latest_index = lines.index(latest)
    stopped = any(
        line.get("type") == STOP_TYPE and line.get("agent_id") == latest.get("agent_id")
        for line in lines[latest_index + 1 :]
    )
    return None if stopped else latest


def view(slug: str) -> dict[str, Any] | None:
    lines = storage.read_comments_lines(slug)
    request = _latest_open_request(lines)
    if request is None:
        return None
    answered = any(
        line.get("type") == ANSWER_TYPE and line.get("request_id") == request["id"] for line in lines
    )
    age_seconds = (storage.utc_now() - datetime.fromisoformat(request["ts"])).total_seconds()
    if answered:
        status = DONE
    elif age_seconds > storage.HAND_OVER_TIMEOUT_SECONDS:
        status = TIMED_OUT
    else:
        status = PENDING
    return {"id": request["id"], "agent_id": request["agent_id"], "requested_ts": request["ts"], "status": status}


def _append(slug: str, line: HandOverRequestLine | HandOverAnswerLine) -> None:
    with storage.comments_file(slug).open("a", encoding="utf-8") as f:
        f.write(line.model_dump_json(exclude_none=True) + "\n")


def _doc_refusal(slug: str) -> JSONResponse | None:
    try:
        state = storage.load_doc_state(slug)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if state is None:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    return None


@router.get("/api/hand-over")
def get_hand_over(doc: str = ""):
    if not bool(doc):
        return JSONResponse(status_code=400, content={"error": "hand-over needs doc"})
    refusal = _doc_refusal(doc)
    if refusal is not None:
        return refusal
    return {"hand_over": view(doc)}


@router.post("/api/hand-over")
def start_hand_over(body: HandOverStartRequest):
    if not bool(body.doc) or not bool(body.agent_id):
        return JSONResponse(status_code=400, content={"error": "hand-over needs doc and agent_id"})
    with storage.write_lock:
        refusal = _doc_refusal(body.doc)
        if refusal is not None:
            return refusal
        if not any(entry.get("agent_id") == body.agent_id for entry in storage.read_listeners(body.doc)):
            return JSONResponse(status_code=404, content={"error": "unknown listener"})
        current = view(body.doc)
        if current is not None and current["agent_id"] == body.agent_id and current["status"] == PENDING:
            return {"ok": True, "id": current["id"]}
        line = HandOverRequestLine(
            doc=body.doc,
            agent_id=body.agent_id,
            text=REQUEST_TEXT,
            id=uuid.uuid4().hex,
            ts=storage.now_iso(),
            template_version=storage.template_version(),
            shared_note=storage.shared_note_snapshot(body.doc),
        )
        _append(body.doc, line)
    return {"ok": True, "id": line.id}


@router.post("/api/hand-over/answer")
def answer_hand_over(body: HandOverAnswerRequest):
    if not bool(body.doc) or not bool(body.hand_over_id) or not bool(body.agent_id):
        return JSONResponse(
            status_code=400, content={"error": "hand-over/answer needs doc, hand_over_id and agent_id"}
        )
    with storage.write_lock:
        refusal = _doc_refusal(body.doc)
        if refusal is not None:
            return refusal
        current = view(body.doc)
        if current is None or current["id"] != body.hand_over_id or current["agent_id"] != body.agent_id:
            return JSONResponse(status_code=404, content={"error": "unknown hand_over_id"})
        if current["status"] != PENDING:
            return JSONResponse(status_code=409, content={"error": "hand-over is not pending"})
        line = HandOverAnswerLine(
            doc=body.doc,
            agent_id=body.agent_id,
            request_id=body.hand_over_id,
            id=uuid.uuid4().hex,
            ts=storage.now_iso(),
        )
        _append(body.doc, line)
    return {"ok": True}


@router.get("/api/onboarding")
def get_onboarding(doc: str, request: Request):
    if storage.load_doc_state(doc) is None:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    base_url = public_base_url(request)
    command = (
        f"Read {base_url}/api/instructions and {base_url}/api/agents.md. "
        f"Then join the thread {base_url}/{doc}/doc.html as a fresh agent: "
        f'POST {base_url}/api/listen {{"doc": "{doc}", "agent_id": "<your own id>"}}, '
        f"read GET {base_url}/api/state?doc={doc} (shared note, sections, replies) "
        "and watch the thread's comments. "
        f"Read GET {base_url}/api/agent-instructions?doc={doc} at start and again after each "
        f"{agent_instructions.CONTROL_LINE_TYPE} line: the owner may have written rules for you."
    )
    return {"command": command}
