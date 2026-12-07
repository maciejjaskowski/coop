"""Hub server for interactive-doc. FastAPI + Uvicorn (see ADR 0020), Pydantic
schema validation on every on-disk file shape (see ADR 0021), split into
focused modules with `tach`-enforced import boundaries (see ADR 0025).
Requires `pip install -r requirements.txt` before
`python3 -m interactive_docs.app` or `uvicorn interactive_docs.app:app` will
run -- this reverses ADR 0013's zero-install-step tradeoff; see ADR 0020 for
why.

One long-lived process serves many independent docs, each in its own
subdirectory of DATA_DIR (see the code/data split note below):

  <DATA_DIR>/<slug>/doc.html       not a real file anymore (ADR superseding 0007) --
                                     GET /<slug>/doc.html is served live from
                                     _template/doc.html instead, with {{DOC_TITLE}}/
                                     {{DOC_SLUG}} substituted per-request
  <DATA_DIR>/<slug>/state.json     that doc's content + comments/replies, owned by Claude Code
                                     -- optionally carries a top-level "group" slug, set at
                                     creation time, which this doc belongs to (or null)
  <DATA_DIR>/<slug>/comments.jsonl that doc's own comment stream, each line tagged "doc": "<slug>"
  <DATA_DIR>/<slug>/listeners.json that doc's registered agent_ids, server-owned
  <DATA_DIR>/<slug>/notes.json     that doc's own user notes (ADR 0034) -- exclusively
                                     browser<->server, structurally never touched by any
                                     agent-facing route (see notes.py's own docstring)
  <DATA_DIR>/<slug>/tasks.json     that doc's own per-doc task list (ADR 0039) -- the agent
                                     creates/advances tasks (new/in-progress/review) through
                                     POST /api/tasks and POST /api/tasks/{id}/status; only the
                                     browser may set "done", via POST /api/tasks/{id}/complete
  <DATA_DIR>/<slug>/agent_instructions.json  that doc's owner-written agent instructions (ADR 0056),
                                     a list of variants with one active; written only through
                                     PUT /api/agent-instructions, read by the agent through GET
  <DATA_DIR>/<slug>/attachments/   agent-authored files, written directly by Claude
                                     Code via its own file-edit tool (same convention as
                                     state.json), never through an HTTP route -- served
                                     inline, unrestricted, because the agent is trusted
  <DATA_DIR>/<slug>/uploads/       browser-uploaded files (ADR 0037, widened by ADR 0040),
                                     one uuid4-named file per upload, any type, referenced
                                     by markdown syntax in whatever comment/section/note
                                     text embeds them -- served with Content-Disposition:
                                     attachment (ADR 0040) unless the file's extension is
                                     one of the trusted image types
                                     (attachments.IMAGE_EXTENSIONS), which keep rendering
                                     inline exactly as before

A "group" is just a label a doc is created with (e.g. "cloudai") -- it does not change
how comments flow (still one comments.jsonl per doc, as always). What it adds is a way
to watch a whole category of docs without knowing each one's slug ahead of time:

  <DATA_DIR>/_groups/<group>/events.jsonl   one line per structural change to this
                                              group's membership -- {"type": "new_doc", slug,
                                              title} when a doc is created into this group,
                                              {"type": "archived", slug} when one of its docs
                                              gets archived. Claude Code tails this file (in
                                              addition to each member doc's own comments.jsonl)
                                              to find out about a new doc without being told
                                              its slug in chat, and to know when to stop
                                              watching an archived one.
  <DATA_DIR>/_groups/<group>/listeners.json same shape and purpose as a doc's own
                                              listeners.json, but for "watching this group"

See the individual route modules (routes_docs, routes_comments,
routes_actions, routes_notes, routes_tasks, routes_attachments,
routes_agent_instructions, groups) for the endpoint list -- this module only wires them together.

All other GET requests serve static files: "/", "/index.html", "/archive",
"/archive.html", "/favicon.ico" (the SVG file favicon.svg) come from CODE_DIR,
"/_template/..." is mounted from CODE_DIR/_template, and any other path is served from
DATA_DIR (see the code/data split note below) via a catch-all route, 404ing if it doesn't
resolve to a real file inside DATA_DIR.

Usage: python3 -m interactive_docs.app [port] [directory], or `uvicorn
interactive_docs.app:app` (in which case PORT/DATA_DIR come only from the env
vars below, not argv). Binds to 127.0.0.1 only -- this is a single-user local
tool, not a service.

Code vs. data split: the mechanism (this package, start-hub.sh, index.html,
archive.html, favicon.svg, _template/) lives in CODE_DIR, always the repo root above
src/interactive_docs/ -- that part is meant to be publishable (e.g. a public
GitHub repo). Every actual doc (its content: work content, comments, etc.)
lives in DATA_DIR instead, which defaults to CODE_DIR (today's behavior,
nothing moves unless asked) but can be pointed anywhere via the
INTERACTIVE_DOCS_DATA env var, or the legacy positional [directory] arg
(which overrides the env var). Point it outside the repo and the repo itself
never contains any doc content.
"""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from interactive_docs import (
    groups,
    hand_over,
    history,
    routes_actions,
    routes_agent_instructions,
    routes_attachments,
    routes_comments,
    routes_docs,
    routes_notes,
    routes_tasks,
    storage,
)

app = FastAPI()


# Sensitive-information middleware (see INTERACTIVE_DOCS_SENSITIVE env var):
# when the hub carries sensitive content, API responses and served doc assets
# (attachments/uploads) get Cache-Control: no-store so browsers and proxies
# never persist them to disk. HTML shell pages (index, archive, doc.html,
# _template/*) are excluded -- they carry no doc content themselves.
@app.middleware("http")
async def sensitive_cache_control(request: Request, call_next):
    response = await call_next(request)
    if not storage.SENSITIVE:
        return response
    path = request.url.path
    if path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    elif (
        path not in ("/", "/index.html", "/archive.html", "/archive", "/favicon.ico")
        and not path.startswith("/_template/")
        and not path.endswith("/doc.html")
    ):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(StarletteHTTPException)
async def _http_exception_handler(request: Request, exc: StarletteHTTPException):
    # An unmatched path/method (e.g. an unknown POST route) hits Starlette's
    # own routing before any of our handlers run, and defaults to
    # {"detail": "..."} -- normalized here to the same {"error": "..."} shape
    # every explicit response in this package already uses.
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.exception_handler(RequestValidationError)
async def _validation_error_handler(request: Request, exc: RequestValidationError):
    # Keeps the {"error": "..."} 400 shape every hand-rolled handler used to
    # return on a bad body, instead of FastAPI's default 422 + {"detail": [...]}
    # -- this is a framework swap, not an API redesign (ADR 0020).
    first = exc.errors()[0]
    field = first.get("loc", ("body",))[-1]
    return JSONResponse(status_code=400, content={"error": f"invalid {field}: {first.get('msg')}"})


app.include_router(groups.router)
app.include_router(routes_comments.router)
app.include_router(hand_over.router)
app.include_router(routes_actions.router)
app.include_router(history.router)
app.include_router(routes_notes.router)
app.include_router(routes_tasks.router)
app.include_router(routes_agent_instructions.router)
app.include_router(routes_attachments.router)

# _template/ (doc.html's own CSS/JS-free single-file template) is part of the
# publishable mechanism half of the repo, same as index.html/archive.html --
# mounted before routes_docs's catch-all route below, which would otherwise
# shadow it (FastAPI/Starlette match routes in registration order).
app.mount("/_template", StaticFiles(directory=storage.TEMPLATE_DIR), name="template")

# routes_docs is included last: its GET /{full_path:path} catch-all must be
# the last route registered, or it would shadow every route registered after
# it (including the /_template mount above).
app.include_router(routes_docs.router)


if __name__ == "__main__":
    import uvicorn

    # Legacy positional CLI args, applied only when actually run as a script
    # (never at import time -- see storage.Config's docstring).
    port = storage.PORT
    data_dir = storage.DATA_DIR
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    if len(sys.argv) > 2:
        data_dir = Path(sys.argv[2]).expanduser().resolve()
    storage.PORT = port
    storage.DATA_DIR = data_dir
    print(f"interactive-doc hub on http://127.0.0.1:{port}/  (code: {storage.CODE_DIR}, data: {data_dir})")
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
