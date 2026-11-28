"""Shared helpers for scripts/collect_metrics.py (ADR 0027).

Lives outside src/interactive_docs's tach-governed module boundaries
(ADR 0025) -- the same precedent set by scripts/check_adr_test_coverage.py
-- so it's free to import directly from the package it reads from. Unlike
the old .claude/hooks/_metrics_common.py this superseded, there's no
self-identity resolution here: the collector never resolves its own
agent_id, it iterates agent_ids read directly out of each doc's own
listeners.json (ADR 0027).
"""
from __future__ import annotations

import json
import os
import re
from typing import Any

from interactive_docs import storage

DATA_DIR = str(storage.DATA_DIR)

STATE_JSON_RE = re.compile(r"^" + re.escape(DATA_DIR) + r"/([^/]+)/state\.json$")

# agent_id here comes from a doc's listeners.json, which a listening client
# writes itself (ADR 0011) -- not harness-controlled the way a hook's own
# session_id is. Defense-in-depth only, but cheap: a slash or ".." must
# never let agent_dir() escape DATA_DIR/_agents, or let a transcript glob
# escape ~/.claude/projects.
SAFE_AGENT_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+$")


def sanitize_agent_id(agent_id: str | None) -> str | None:
    if agent_id is not None and SAFE_AGENT_ID_RE.match(agent_id) and agent_id not in (".", ".."):
        return agent_id
    return None


def doc_slug_for_path(file_path: str | None) -> str | None:
    """<slug> if file_path is DATA_DIR/<slug>/state.json, else None."""
    if file_path is None:
        return None
    m = STATE_JSON_RE.match(os.path.normpath(os.path.abspath(
        os.path.expanduser(file_path)
    )))
    return str(m.group(1)) if m is not None else None


def agent_dir(agent_id: str) -> str:
    d = os.path.join(DATA_DIR, "_agents", agent_id)
    os.makedirs(d, exist_ok=True)
    return d


def metrics_path(agent_id: str) -> str:
    return os.path.join(agent_dir(agent_id), "metrics.jsonl")


def append_jsonl(path: str, obj: dict[str, Any]) -> None:
    with open(path, "a") as f:
        f.write(json.dumps(obj) + "\n")


def read_json(path: str, default: Any) -> Any:
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def write_json_atomic(path: str, obj: dict[str, Any]) -> None:
    tmp = str(path) + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f)
    os.replace(tmp, path)
