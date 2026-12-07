"""Section version history: per-version query and search across sections,
history entries, comments and replies. Snapshots are written by
storage.rewrite_section_html (ADR 0048). ADR 0050.

May depend on models.py and storage.py only.
"""

from __future__ import annotations

import html
import itertools
import re
from typing import Iterator

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from interactive_docs import storage
from interactive_docs.models import (
    DocTarget,
    HistoryListResponse,
    HistoryMatch,
    HistorySearchResponse,
    HistoryVersionResponse,
    HistoryVersionSummary,
    ReplyEntry,
)

router = APIRouter()

_SCRIPT_PATTERN = re.compile(r"<script\b[^>]*>(.*?)</script>", re.IGNORECASE | re.DOTALL)
_STYLE_PATTERN = re.compile(r"<style\b[^>]*>.*?</style>", re.IGNORECASE | re.DOTALL)
_TAG_PATTERN = re.compile(r"<[^>]+>")
_WHITESPACE_PATTERN = re.compile(r"\s+")


def plain_text(markup: str) -> str:
    visible_scripts = _SCRIPT_PATTERN.sub(lambda m: f" [script removed: {m.group(1).strip()}] ", markup)
    unescaped = html.unescape(_TAG_PATTERN.sub(" ", _STYLE_PATTERN.sub(" ", visible_scripts)))
    return _WHITESPACE_PATTERN.sub(" ", unescaped).strip()


def _snippet(text: str, position: int, query_length: int) -> str:
    radius = storage.HISTORY.search_snippet_radius
    start = max(0, position - radius)
    end = min(len(text), position + query_length + radius)
    return text[start:end]


def _candidates(target: DocTarget) -> Iterator[HistoryMatch]:
    base = {"section_id": target.id, "section_title": target.title}
    yield HistoryMatch(kind="section", snippet=plain_text(target.title or "") + " " + plain_text(target.html or ""), **base)
    for index, entry in enumerate(target.history or []):
        yield HistoryMatch(kind="history", index=index, snippet=plain_text(entry.html), ts=entry.ts, author=entry.author, **base)
    for comment in target.comments:
        yield HistoryMatch(kind="comment", id=comment.id, snippet=comment.text, ts=comment.ts, **base)
    for reply in target.replies:
        if isinstance(reply, ReplyEntry):
            yield HistoryMatch(kind="reply", id=reply.id, snippet=reply.text, ts=reply.ts, **base)
        else:
            yield HistoryMatch(kind="reply", snippet=reply, **base)


def _unlanded_candidates(doc: str, titles: dict[str, str | None]) -> Iterator[HistoryMatch]:
    for comment in storage.unlanded_comments(doc):
        yield HistoryMatch(
            kind="comment",
            section_id=comment.section_id,
            section_title=titles.get(comment.section_id),
            id=comment.id,
            snippet=comment.text,
            ts=comment.ts,
        )


def search(doc: str, targets: list[DocTarget], query: str) -> list[HistoryMatch]:
    needle = query.lower()
    matches: list[HistoryMatch] = []
    titles = {target.id: target.title for target in targets}
    candidates = itertools.chain(
        (candidate for target in targets for candidate in _candidates(target)),
        _unlanded_candidates(doc, titles),
    )
    for candidate in candidates:
        position = candidate.snippet.lower().find(needle)
        if position < 0:
            continue
        matches.append(
            candidate.model_copy(update={"snippet": _snippet(candidate.snippet, position, len(needle))})
        )
        if len(matches) >= storage.HISTORY.search_max_matches:
            return matches
    return matches


@router.get("/api/history")
def get_history(doc: str = "", q: str = "", section_id: str = "", index: int | None = None):
    targets = storage.doc_targets(doc) if bool(doc) else None
    if targets is None:
        return JSONResponse(status_code=404, content={"error": "unknown doc"})
    if bool(section_id):
        target = next((candidate for candidate in targets if candidate.id == section_id), None)
        if target is None:
            return JSONResponse(status_code=404, content={"error": "unknown section_id"})
        history = target.history or []
        if index is None:
            return HistoryListResponse(
                doc=doc,
                section_id=section_id,
                max_entries=storage.HISTORY.max_entries,
                versions=[HistoryVersionSummary(index=i, ts=e.ts, author=e.author) for i, e in enumerate(history)],
            )
        if not 0 <= index < len(history):
            return JSONResponse(status_code=404, content={"error": "unknown version index"})
        entry = history[index]
        return HistoryVersionResponse(
            doc=doc, section_id=section_id, index=index, html=entry.html, ts=entry.ts, author=entry.author
        )
    matches = search(doc, targets, q) if bool(q) else []
    return HistorySearchResponse(doc=doc, q=q, matches=matches)
