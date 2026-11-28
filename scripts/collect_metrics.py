#!/usr/bin/env python3
"""Standalone polling metrics collector, implementing ADR 0027. Not invoked
by any Claude Code hook and not part of the hub's own request-serving
process -- run on a fixed interval by this machine's own cron daemon
instead.

Token counts (ADR 0032) come from whatever `interactive_docs.token_usage`
`TokenUsageSource` is configured on `storage._token_usage_source()` --
transcript `usage` fields are no longer read directly here. Unconfigured
means no `tokens` field is recorded, same as any other unavailable metric
value.

Cron line (per ADR 0027 "Scheduling" -- this is documentation only; do NOT
install it into the live crontab without the user's confirmation first,
since crontab is a machine-wide resource outside this repo's scope):

    */5 * * * * INTERACTIVE_DOCS_DATA=<data-dir> <this-repo>/.venv/bin/python <this-repo>/scripts/collect_metrics.py >> ~/.logs/interactive-docs-metrics.log 2>&1

Each run, for every doc under DATA_DIR whose state.json `version` has
advanced since the last run (a cursor this script persists itself at
DATA_DIR/_agents/_collector/<slug>.json -- deliberately outside any
individual agent's own DATA_DIR/_agents/<agent_id>/ dir, since it isn't
agent-specific): reads that doc's listeners.json (ADR 0011) for every
currently-listening agent_id, and for each one locates its own session
transcript by globbing every session-storage subdirectory under
~/.claude/projects/ for a file named after that agent_id (ADR 0027
"Identity/lookup" -- not a cwd-anchored path, since this script has no way
to know the reacting agent's working directory). Zero or more than one
match is a documented gap: that agent_id is skipped for this run, not
guessed at.

Within a located transcript, write-time detection and latency computation
work as follows: a Write/Edit/MultiEdit tool_use entry whose own target
path matches DATA_DIR/<slug>/state.json is correlated to its own
tool_result entry by their shared id, and that result entry's own
timestamp is the write time. Since this script has no live "current turn"
to scope that search by (unlike the Stop hook it replaces), the search is
instead scoped to writes at or after the doc's own latest comment
timestamp -- a best-effort "which comment was this reacting to" anchor.

Dedup: the per-doc cursor file also records, per agent_id, the latest
comment timestamp already turned into a metrics line for that agent. A
later run never re-emits a line for a comment cycle already recorded
there, even though it re-scans the same transcript and doc every time.

Known accepted gaps (ADR 0027 consequences -- all genuinely permanent, not
retried): a transcript already cleaned up by retention before this script
next runs; a write made in a way this script can't detect at all (e.g. via
Bash, with no structured target-path field to match against); and an
agent_id whose transcript glob resolves to zero or more than one file
(missing, or the sub-agent/parent-session identity collision the ADR
documents). None of these block the per-doc `version` cursor from
advancing, since retrying them again next run would never help.

By contrast, a transcript that *exists* but doesn't yet contain a touched
doc's matching write (ordinary polling-cadence lag -- e.g. this run's cron
fired mid-turn, before the agent's own tool call had finished) is NOT
treated as permanent: the per-doc `version` cursor is deliberately held
back in that case so the next run re-checks the same transcript once it's
caught up, instead of silently losing that write's metrics forever. The
only cost is that a doc with a genuinely undetectable write (the Bash case
above) gets harmlessly re-scanned every run forever rather than being
skipped after one attempt.

Failure handling: any per-(doc, agent_id) failure appends an error record
to that agent's own metrics.jsonl rather than raising or writing elsewhere,
and does not stop the run from processing the remaining docs/agents.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _SCRIPT_DIR)
sys.path.insert(0, os.path.join(_SCRIPT_DIR, "..", "src"))

from metrics_common import (  # noqa: E402
    DATA_DIR, append_jsonl, doc_slug_for_path, metrics_path,
    read_json, sanitize_agent_id, write_json_atomic,
)
from interactive_docs import storage  # noqa: E402

SESSION_STORAGE_ROOT = Path.home() / ".claude" / "projects"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _collector_cursor_path(slug: str) -> str:
    d = os.path.join(DATA_DIR, "_agents", "_collector")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{slug}.json")


def _iter_doc_slugs():
    for child in sorted(storage.DATA_DIR.iterdir()):
        if child.name.startswith("_"):
            continue  # internal dirs like _agents/_groups are not docs
        if child.is_dir() and (child / "state.json").exists():
            yield child.name


def _find_transcript(agent_id: str, root: Path | None = None) -> Path | None:
    """The one session transcript file named after `agent_id`, found by
    globbing every session-storage subdirectory under `root` (ADR 0027).
    None if zero or more than one match -- a documented gap, not guessed at.
    """
    if root is None:
        root = SESSION_STORAGE_ROOT  # read at call time, not def time, so
        # tests can monkeypatch the module-level global.
    safe = sanitize_agent_id(agent_id)
    if safe is None:
        return None
    matches = sorted(Path(root).glob(f"*/{safe}.jsonl"))
    if len(matches) != 1:
        return None
    return matches[0]


def _iter_transcript(path):
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def _tool_use_blocks(entry):
    msg = entry.get("message")
    if not isinstance(msg, dict):
        return
    content = msg.get("content")
    if not isinstance(content, list):
        return
    for block in content:
        if isinstance(block, dict) and block.get("type") == "tool_use":
            yield block


def _tool_result_timestamps(entries):
    """tool_use_id -> the matching tool_result entry's own `timestamp`."""
    out = {}
    for e in entries:
        if e.get("type") != "user":
            continue
        msg = e.get("message")
        if not isinstance(msg, dict):
            continue
        content = msg.get("content")
        if not isinstance(content, list):
            continue
        for block in content:
            if isinstance(block, dict) and block.get("type") == "tool_result":
                tool_use_id = block.get("tool_use_id")
                if tool_use_id:
                    out[tool_use_id] = e.get("timestamp")
    return out


def _parse_transcript_ts(ts):
    try:
        return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return None


def _write_times_for_doc_since(entries, slug, since_dt):
    """Sorted write-completion datetimes (each matching tool_result's own
    timestamp) for every Write/Edit/MultiEdit call targeting `slug`'s
    state.json anywhere in `entries`, at or after `since_dt`."""
    results = _tool_result_timestamps(entries)
    times = []
    for e in entries:
        for block in _tool_use_blocks(e):
            if block.get("name") not in ("Write", "Edit", "MultiEdit"):
                continue
            if doc_slug_for_path((block.get("input") or {}).get("file_path")) != slug:
                continue
            dt = _parse_transcript_ts(results.get(block.get("id")))
            if dt is None:
                continue
            if since_dt is not None and dt < since_dt:
                continue
            times.append(dt)
    times.sort()
    return times


def _compressed_between(entries, start_dt, end_dt):
    for e in entries:
        if not e.get("isCompactSummary"):
            continue
        dt = _parse_transcript_ts(e.get("timestamp"))
        if dt is not None and start_dt <= dt <= end_dt:
            return True
    return False


def _latest_comment_ts(state_json_path):
    """Max `ts` found in any section's `comments` array, recursively through
    nested items/tabs -- see ADR 0027's latency-computation best-effort
    anchor above."""
    data = read_json(state_json_path, None)
    if not isinstance(data, dict):
        return None

    best = None

    def walk(node):
        nonlocal best
        if not isinstance(node, dict):
            return
        for c in node.get("comments") or []:
            ts = c.get("ts") if isinstance(c, dict) else None
            if ts:
                try:
                    dt = datetime.fromisoformat(ts)
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    if best is None or dt > best:
                        best = dt
                except ValueError:
                    pass
        for key in ("items", "tabs", "sections"):
            for child in node.get(key) or []:
                walk(child)

    for section in data.get("sections") or []:
        walk(section)
    return best


def _latency_ms(write_dt, comment_dt):
    comment_dt = comment_dt if comment_dt.tzinfo else comment_dt.replace(tzinfo=timezone.utc)
    return round((write_dt - comment_dt).total_seconds() * 1000)


def _process_doc(slug: str, cursor: dict[str, Any]) -> None:
    state = storage._load_doc_state(slug)
    if state is None:
        return
    if cursor.get("version") == state.version:
        return  # no-op: version hasn't advanced since the last run

    comment_dt = _latest_comment_ts(str(storage._state_file(slug)))
    if comment_dt is None:
        cursor["version"] = state.version  # nothing to track yet, safe to advance
        return
    agents = cursor.setdefault("agents", {})

    # Held back (not set to state.version below) if any listener's located
    # transcript doesn't yet contain this comment's matching write -- see
    # module docstring's "Known accepted gaps" vs. ordinary polling lag.
    should_advance = True

    for listener in storage._read_listeners(slug):
        agent_id = sanitize_agent_id(listener.get("agent_id"))
        if agent_id is None:
            continue

        agent_cursor = agents.setdefault(agent_id, {})
        last_comment_ts = agent_cursor.get("last_comment_ts")
        if last_comment_ts is not None:
            try:
                last_dt = datetime.fromisoformat(last_comment_ts)
                if last_dt.tzinfo is None:
                    last_dt = last_dt.replace(tzinfo=timezone.utc)
                if comment_dt <= last_dt:
                    continue  # already recorded -- dedup
            except ValueError:
                pass

        transcript_path = _find_transcript(agent_id)
        if transcript_path is None:
            continue  # zero or ambiguous match -- documented gap, skip

        try:
            entries = list(_iter_transcript(transcript_path))
            write_times = _write_times_for_doc_since(entries, slug, comment_dt)
            if not write_times:
                # Transcript exists but doesn't contain the matching write
                # yet -- ordinary polling lag, not a permanent gap. Hold the
                # doc's version cursor back so the next run retries it.
                should_advance = False
                continue

            line = {
                "type": "metric",
                "doc": slug,
                "agent_id": agent_id,
                "ts": _now_iso(),
                "compressed_since_last": _compressed_between(entries, comment_dt, write_times[-1]),
                "ack_latency_ms": _latency_ms(write_times[0], comment_dt),
                "final_latency_ms": _latency_ms(write_times[-1], comment_dt),
            }
            token_source = storage._token_usage_source()
            if token_source is not None:
                usage = token_source.usage_for_session(agent_id, comment_dt, write_times[-1])
                if usage is not None:
                    line["tokens"] = usage.as_dict()
            append_jsonl(metrics_path(agent_id), line)

            agent_cursor["last_comment_ts"] = comment_dt.isoformat()
        except Exception as e:
            try:
                append_jsonl(metrics_path(agent_id), {
                    "type": "error",
                    "source": "collect_metrics",
                    "doc": slug,
                    "reason": repr(e),
                    "ts": _now_iso(),
                })
            except Exception:
                pass

    if should_advance:
        cursor["version"] = state.version


def main() -> None:
    for slug in _iter_doc_slugs():
        cursor_path = _collector_cursor_path(slug)
        cursor = read_json(cursor_path, {})
        try:
            _process_doc(slug, cursor)
        except Exception as e:
            # A failure here is doc-level, before any agent_id is known, so
            # it can't be filed under a specific agent's own metrics.jsonl
            # the way per-(doc, agent_id) failures inside _process_doc are.
            # Logged to stderr (captured by the cron redirect) instead --
            # never allowed to stop the remaining docs in this run, per
            # ADR 0027's documented failure-handling intent.
            print(f"collect_metrics: doc {slug!r} failed: {e!r}", file=sys.stderr)
            continue
        write_json_atomic(cursor_path, cursor)


if __name__ == "__main__":
    main()
