"""GET /api/tasks, POST /api/tasks, POST /api/tasks/{id}/status, POST
/api/tasks/{id}/complete (ADR 0039): a doc's own tasks.json.

Unlike routes_notes.py's "agent never touches this file" invariant, tasks.json
is deliberately two-sided: the agent creates a task and advances it through
new -> in-progress -> review (POST /api/tasks, POST /api/tasks/{id}/status),
while only the browser/user may ever set it to "done"
(POST /api/tasks/{id}/complete). Both sides go through these endpoints only,
never a direct file edit -- see ADR 0039 for why this follows ADR 0028/0031/
0035's precedent instead of ADR 0034's "agent writes the file directly" one.

Depends on models.py and tasks.py only, same shape as routes_notes.py's
relationship to notes.py.
"""

from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from interactive_docs import tasks
from interactive_docs.models import CompleteTaskRequest, CreateTaskRequest, SetTaskStatusRequest

router = APIRouter()


@router.get("/api/tasks")
def get_tasks(doc: str):
    try:
        exists = tasks.doc_exists(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if not exists:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    return [task.model_dump() for task in tasks.read_tasks(doc)]


@router.post("/api/tasks")
def create_task(body: CreateTaskRequest):
    doc = body.doc
    name = body.name
    if not bool(doc) or not bool(name):
        return JSONResponse(status_code=400, content={"error": "tasks needs doc and name"})
    try:
        exists = tasks.doc_exists(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if not exists:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    error = tasks.validate_name(name)
    if error is not None:
        return JSONResponse(status_code=400, content={"error": error})
    task = tasks.create_task(doc, name)
    return {"ok": True, "task": task.model_dump()}


@router.post("/api/tasks/{task_id}/status")
def set_task_status(task_id: str, body: SetTaskStatusRequest):
    doc = body.doc
    status = body.status
    if not bool(doc) or not bool(status):
        return JSONResponse(status_code=400, content={"error": "tasks/status needs doc and status"})
    try:
        exists = tasks.doc_exists(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if not exists:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    if status not in tasks.TASK_AGENT_STATUSES:
        return JSONResponse(
            status_code=400,
            content={
                "error": (
                    f"status must be one of {tasks.TASK_AGENT_STATUSES} -- "
                    "'done' may only be set via POST /api/tasks/{id}/complete"
                )
            },
        )
    updated = tasks.set_status(doc, task_id, status)
    if updated is None:
        return JSONResponse(status_code=404, content={"error": "unknown task_id"})
    return {"ok": True, "task": updated.model_dump()}


@router.post("/api/tasks/{task_id}/complete")
def complete_task(task_id: str, body: CompleteTaskRequest):
    doc = body.doc
    if not bool(doc):
        return JSONResponse(status_code=400, content={"error": "tasks/complete needs doc"})
    try:
        exists = tasks.doc_exists(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if not exists:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    updated = tasks.complete_task(doc, task_id)
    if updated is None:
        return JSONResponse(status_code=404, content={"error": "unknown task_id"})
    return {"ok": True, "task": updated.model_dump()}
