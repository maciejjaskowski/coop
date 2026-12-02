"""/api/docs (list/create), /api/docs/archive, /api/state, /api/metrics,
/api/instructions, /api/agents.md, and the static-page routes (ADR 0025).

May depend on models.py, storage.py, groups.py, and attachments.py (needed
only for IMAGE_EXTENSIONS, to decide the catch-all's Content-Disposition
behavior per ADR 0040), but not on routes_comments.py or routes_actions.py.
"""

from __future__ import annotations

import json

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse

from interactive_docs import attachments, groups, storage
from interactive_docs.models import ArchiveDocRequest, CreateDocRequest, DocState, DocTarget

router = APIRouter()

RESERVED_SLUGS = {"api", "index.html", ".", ".."}


@router.get("/api/docs")
def list_docs(archived: str = "0", group: str | None = None):
    want_archived = archived == "1"
    want_group = group
    candidates = []
    for child in storage.DATA_DIR.iterdir():
        if child.name.startswith("_"):
            continue  # internal dirs like _template are not real docs
        is_archived = storage._archived_marker(child.name).exists()
        if is_archived != want_archived:
            continue
        if child.is_dir() and (child / "state.json").exists():
            candidates.append(child)
    # Most recently touched (state.json edited or commented on) first --
    # not alphabetical -- so active threads surface at the top of the hub.
    candidates.sort(key=storage._last_activity, reverse=True)
    docs = []
    for child in candidates:
        # ADR 0046: _load_doc_state now raises json.JSONDecodeError (rather
        # than folding it into None) for a state.json that fails to parse --
        # a real corruption signal now that writes are atomic, not a
        # read-during-write race. This is the one place that still must
        # tolerate it per-doc: one corrupt doc should be skipped from the
        # listing, not take the whole /api/docs response down with it.
        try:
            state = storage._load_doc_state(child.name)
        except json.JSONDecodeError:
            continue
        if state is None:
            continue
        if bool(want_group) and state.group != want_group:
            continue
        all_ids = storage._collect_reply_ids(state)
        read_ids = storage._load_read_ids(child.name)
        docs.append(
            {
                "slug": child.name,
                "title": state.title or child.name,
                "group": state.group,
                "listeners": storage._read_listeners(child.name),
                "has_unread": bool(all_ids - read_ids),
                "tag_counts": storage._tag_counts(state),
                # Sibling to tag_counts above: same per-doc counts-row idea,
                # but for the fixed implementation_status enum instead of
                # free-text tags. index.html renders this as a second counts
                # row under each doc card.
                "work_status_counts": storage._work_status_counts(state),
            }
        )
    return docs


@router.get("/api/instructions")
def get_instructions():
    # Proxied fresh from disk on every request (never cached/copied into
    # this file) so it can never drift out of sync with the real skill.
    skill_file = storage.CODE_DIR / "SKILL.md"
    if not skill_file.exists():
        return JSONResponse(status_code=404, content={"error": "SKILL.md not found"})
    return PlainTextResponse(
        skill_file.read_text(encoding="utf-8"), media_type="text/markdown; charset=utf-8"
    )


@router.get("/api/agents.md")
def get_agents_md(request: Request):
    # agents/coop-api.md hardcodes `localhost:7010` / `http://127.0.0.1:7010`
    # as its on-disk default (same-machine Claude Code reading it straight
    # off disk has no request to derive an address from). A remote/sandboxed
    # agent fetching this route instead -- e.g. the pi-rpc bridge's `pi`
    # subprocess, which may run in a different network namespace/container
    # and reach the hub through PI_BRIDGE_HUB_URL rather than localhost --
    # needs the address that actually worked for *this* request, not the
    # doc's hardcoded default. Proxied fresh from disk on every request
    # (never cached/copied into this file), same live-proxy pattern as
    # GET /api/instructions above, with the literal addresses substituted
    # for the incoming request's own base URL.
    coop_api_file = storage.CODE_DIR / "agents" / "coop-api.md"
    if not coop_api_file.exists():
        return JSONResponse(status_code=404, content={"error": "agents/coop-api.md not found"})
    base_url = str(request.base_url).rstrip("/")
    host_port = base_url.split("://", 1)[-1]
    content = coop_api_file.read_text(encoding="utf-8")
    content = content.replace("http://127.0.0.1:7010", base_url).replace("localhost:7010", host_port)
    return PlainTextResponse(content, media_type="text/markdown; charset=utf-8")


@router.get("/archive")
def archive_page():
    html = (storage.CODE_DIR / "archive.html").read_text(encoding="utf-8")
    html = html.replace("{{SENSITIVE_MODE}}", "1" if storage.SENSITIVE else "0")
    return HTMLResponse(html)


@router.get("/archive.html")
def archive_page_html():
    html = (storage.CODE_DIR / "archive.html").read_text(encoding="utf-8")
    html = html.replace("{{SENSITIVE_MODE}}", "1" if storage.SENSITIVE else "0")
    return HTMLResponse(html)


@router.get("/")
@router.get("/index.html")
def index_page():
    html = (storage.CODE_DIR / "index.html").read_text(encoding="utf-8")
    html = html.replace("{{SENSITIVE_MODE}}", "1" if storage.SENSITIVE else "0")
    return HTMLResponse(html)


@router.get("/api/state")
def get_state(doc: str = ""):
    try:
        state_file = storage._state_file(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if state_file.exists() and state_file.is_relative_to(storage.DATA_DIR):
        state = storage._load_doc_state(doc)
        if state is None:
            return JSONResponse(
                status_code=404, content={"error": "unknown doc", "version": 0, "sections": []}
            )
        # Viewing a doc IS "marking it read" -- no separate endpoint, no
        # button: every reply id present right now gets recorded, and the
        # ids that were still unread just before this call are reported
        # back once (as _unread_reply_ids) so the page can highlight them.
        all_ids = storage._collect_reply_ids(state)
        read_ids = storage._load_read_ids(doc)
        unread_ids = all_ids - read_ids
        if unread_ids:
            storage._save_read_ids(doc, read_ids | all_ids)
        payload = state.model_dump(exclude_none=True)
        payload["_unread_reply_ids"] = sorted(unread_ids)
        # Same per-doc counts GET /api/docs already attaches to each doc card
        # on the hub home page -- reused as-is (no separate counting logic)
        # so a single doc's own page can render the identical tag/work-status
        # summary.
        payload["tag_counts"] = storage._tag_counts(state)
        payload["work_status_counts"] = storage._work_status_counts(state)
        # Same per-doc listeners list GET /api/docs already attaches to each
        # doc card -- reused as-is so doc.html can show who is currently
        # listening on this specific document (read-only, no new endpoint).
        payload["listeners"] = storage._read_listeners(doc)
        # ADR 0041: a derived, transient field, never part of DocState/
        # state.json -- read fresh from the shared_note_proposal.json
        # sidecar on every request, null/omitted when no proposal is
        # pending for this doc.
        proposal = storage._load_shared_note_proposal(doc)
        if proposal is not None:
            payload["pending_shared_note_proposal"] = proposal.model_dump()
        return payload
    return JSONResponse(status_code=404, content={"error": "unknown doc", "version": 0, "sections": []})


@router.get("/api/metrics")
def get_metrics(doc: str = ""):
    # ADR 0027's collector writes per-agent metrics.jsonl files, not
    # anything doc-keyed -- this is the read side, regrouping by doc/agent_id
    # into a UI-ready summary (storage._metrics_summary). Read-only: never
    # writes anything, unlike every other route in this module.
    if storage._load_doc_state(doc) is None:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    return storage._metrics_summary(doc).model_dump()


@router.get("/api/metrics/cache-creation-series")
def get_cache_creation_series(doc: str = "", agent_id: str = ""):
    # One agent card's own per-minute cache-creation chart (ADR 0032's
    # TokenUsageSource, extended for a time series rather than one summed
    # scalar). agent_id IS the VictoriaMetrics `session.id` label value
    # (ADR 0011) -- no separate resolution step needed. Read-only,
    # best-effort: an unreachable/unconfigured backend returns an empty
    # series, same as every other OTel-sourced value in this module, never
    # a 404/500 for what is just "no chart data yet".
    if storage._load_doc_state(doc) is None:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    if not agent_id:
        return JSONResponse(status_code=400, content={"error": "cache-creation-series needs agent_id"})
    return {"agent_id": agent_id, "points": storage._cache_creation_series(agent_id)}


@router.post("/api/docs/archive")
def archive_doc(body: ArchiveDocRequest):
    doc = body.doc
    archived = body.archived
    if not bool(doc):
        return JSONResponse(status_code=400, content={"error": "docs/archive needs doc"})
    try:
        marker = storage._archived_marker(doc)
    except ValueError:
        return JSONResponse(status_code=400, content={"error": "bad doc slug"})
    if not marker.parent.is_dir():
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    with storage._write_lock:
        if archived:
            marker.touch()
            # Tell anyone watching this doc's group to stop tailing it --
            # only on archiving, not on unarchiving (an unarchived doc
            # doesn't need re-announcing, it was never un-announced).
            state = storage._load_doc_state(doc)
            group = state.group if state else None
            if bool(group):
                groups._append_group_event(group, {"type": "archived", "slug": doc})
        else:
            marker.unlink(missing_ok=True)
    return {"ok": True}


@router.post("/api/docs")
def create_doc(body: CreateDocRequest):
    title = body.title
    if not isinstance(title, str) or not title.strip():
        return JSONResponse(status_code=400, content={"error": "title must be a non-empty string"})
    title = title.strip()
    base_slug = storage._slugify(title)
    if not base_slug:
        return JSONResponse(status_code=400, content={"error": "title produced an empty slug"})

    group = body.group
    if group is not None:
        if not group.strip():
            return JSONResponse(
                status_code=400, content={"error": "group must be a non-empty string if provided"}
            )
        group = storage._slugify(group)
        if not group:
            return JSONResponse(status_code=400, content={"error": "group produced an empty slug"})

    with storage._write_lock:
        slug = base_slug
        n = 2
        while slug in RESERVED_SLUGS or (storage.DATA_DIR / slug).exists():
            slug = f"{base_slug}-{n}"
            n += 1

        doc_dir = storage.DATA_DIR / slug
        doc_dir.mkdir(parents=True)
        # No doc.html is written here anymore -- see the ADR superseding 0007:
        # GET /<slug>/doc.html below now serves _template/doc.html live, with
        # {{DOC_TITLE}}/{{DOC_SLUG}} substituted per-request, the same
        # live-proxy pattern /api/instructions already uses for SKILL.md.

        state = DocState(
            title=title,
            version=1,
            group=group,
            sections=[
                DocTarget(
                    id="general",
                    title="General",
                    html="<p>Start writing — a comment here kicks off the conversation.</p>",
                ),
                DocTarget(
                    id="artifacts",
                    title="Artifacts",
                    html=(
                        "<p>Files, reports, and other artifacts produced while working this "
                        "doc — listed here as they're created.</p>"
                    ),
                ),
                # Reserved id the shared-note UI anchors to (ADR 0036) -- every
                # new doc gets it from the start now; POST /api/shared-note/section
                # remains as a backfill path for docs created before this.
                DocTarget(
                    id=storage.SHARED_NOTE_SECTION_ID,
                    title=storage.SHARED_NOTE_SECTION_TITLE,
                    html="",
                ),
            ],
        )
        storage._write_doc_state(slug, state)

        if group is not None:
            groups._append_group_event(group, {"type": "new_doc", "slug": slug, "title": title})

    return {"slug": slug}


@router.get("/{slug}/doc.html")
def serve_doc_html(slug: str):
    # See the ADR superseding 0007: doc.html is no longer copied per-doc at
    # creation time (create_doc above). Instead it's served live from the one
    # shared _template/doc.html, read fresh from disk on every request (same
    # live-proxy philosophy as GET /api/instructions proxying SKILL.md, ADR
    # 0022) with {{DOC_SLUG}}/{{DOC_TITLE}} substituted per-request instead of
    # once at copy time. Registered before the generic catch-all below so it
    # takes priority over any pre-existing per-doc doc.html file left behind
    # from before this change (those are now dead, unread files -- kept only
    # as rollback-safety, deliberately not deleted).
    #
    # A doc's existence is still checked exactly like every other per-doc
    # route: state.json must exist and parse. An unknown slug 404s with the
    # same shape serve_doc_asset already used for a missing file.
    state = storage._load_doc_state(slug)
    if state is None:
        return JSONResponse(status_code=404, content={"error": "not found"})
    template_html = (storage.TEMPLATE_DIR / "doc.html").read_text(encoding="utf-8")
    title = state.title or slug
    doc_html = template_html.replace("{{DOC_SLUG}}", slug).replace("{{DOC_TITLE}}", title).replace("{{SENSITIVE_MODE}}", "1" if storage.SENSITIVE else "0")
    return HTMLResponse(doc_html)


@router.get("/{full_path:path}")
def serve_doc_asset(full_path: str):
    # Everything that isn't one of the explicit routes above is doc content:
    # <slug>/doc.html and any other per-doc asset, all served from DATA_DIR.
    # Traversal guard mirrors storage._safe_name/_doc_dir: the resolved path
    # must still be inside DATA_DIR.
    try:
        target = (storage.DATA_DIR / full_path).resolve()
    except (OSError, ValueError):
        return JSONResponse(status_code=404, content={"error": "not found"})
    if not target.is_relative_to(storage.DATA_DIR) or not target.is_file():
        return JSONResponse(status_code=404, content={"error": "not found"})
    # ADR 0040: a file under <slug>/uploads/ is browser-uploaded, not
    # agent-authored, so it's served as a forced download unless its
    # extension is one of the original trusted image types
    # (attachments.IMAGE_EXTENSIONS) -- those keep rendering inline exactly
    # as before, matching the user's own expectation for pasted screenshots.
    # Any other upload type (csv, pdf, html, log, zip, ...) can never execute
    # or render inline the way an agent-authored <slug>/attachments/ file
    # does. Checked by relative path shape (the second path component under
    # DATA_DIR), not by content-type (not available at serve time).
    relative_parts = target.relative_to(storage.DATA_DIR).parts
    is_upload = len(relative_parts) >= 2 and relative_parts[1] == "uploads"
    if is_upload and target.suffix.lower() not in attachments.IMAGE_EXTENSIONS:
        return FileResponse(target, headers={"Content-Disposition": "attachment"})
    return FileResponse(target)
