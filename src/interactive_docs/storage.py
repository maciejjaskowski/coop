"""Everything that reads or writes a doc's own files, independent of groups
or HTTP (ADR 0025): app config, slug/path helpers, the state.json read/write
path, read-tracking, listener bookkeeping, and doc-state computation helpers.

May depend on models.py only.
"""

from __future__ import annotations

import contextlib
import functools
import json
import os
import re
import tempfile
import threading
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Annotated, Any, Iterator, TypeVar

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from interactive_docs.models import (
    AgentMetricsSummary,
    CommentEntry,
    CommentLine,
    DocState,
    DocTarget,
    HistoryEntry,
    LatencyStats,
    ListenerEntry,
    MetricsAggregate,
    MetricsLine,
    MetricsSummary,
    ReadState,
    ReplyEntry,
    SharedNoteProposal,
    UnlandedComment,
)
from interactive_docs.token_usage import OTelTokenUsageSource, TokenUsageSource

CODE_DIR = Path(__file__).resolve().parent.parent.parent
TEMPLATE_DIR = CODE_DIR / "_template"
write_lock = threading.Lock()
_metrics_write_lock = threading.Lock()
SLUG_CHARACTERS = "a-z0-9"
DOC_SLUG_PATTERN = re.compile(rf"[{SLUG_CHARACTERS}-]+")
COMMENT_ID_MAX_LENGTH = 64
COMMENT_ID_PATTERN = re.compile(rf"[A-Za-z0-9_-]{{1,{COMMENT_ID_MAX_LENGTH}}}")


def is_valid_comment_id(comment_id) -> bool:
    return isinstance(comment_id, str) and COMMENT_ID_PATTERN.fullmatch(comment_id) is not None

# Matches _template/doc.html's own header marker comment, e.g.
# "<!-- interactive-doc template version: 38 (2026-11-27). ...". Cached by
# the template file's mtime (not import-time, not request-count) so an edit
# to the template is picked up on the very next append without a server
# restart, while a hot loop of appends doesn't re-read+re-regex the file
# every single time.
_TEMPLATE_VERSION_RE = re.compile(r"interactive-doc template version:\s*(\d+)")
_template_version_cache_mtime: float | None = None
_template_version_cache_value: int | None = None


def template_version() -> int | None:
    # Read fresh (by mtime) from _template/doc.html's own header comment --
    # see ADR superseding 0007 (live template serving + template_version
    # tagging). None if the file is missing or the marker comment can't be
    # found/parsed; callers treat that as "omit the field", not an error.
    global _template_version_cache_mtime, _template_version_cache_value
    template_file = TEMPLATE_DIR / "doc.html"
    try:
        mtime = template_file.stat().st_mtime
    except OSError:
        return None
    if _template_version_cache_mtime != mtime:
        try:
            text = template_file.read_text(encoding="utf-8")
        except OSError:
            return None
        match = _TEMPLATE_VERSION_RE.search(text)
        _template_version_cache_mtime = mtime
        _template_version_cache_value = int(match.group(1)) if match else None
    return _template_version_cache_value

# Mirrors scripts/metrics_common.py's own SAFE_AGENT_ID_RE (ADR 0027):
# agent_id here is caller-supplied over HTTP, so a slash or ".." must never
# let a metrics path escape DATA_DIR/_agents. Duplicated rather than
# imported -- src may not depend on scripts/ (ADR 0025's module boundary).
_SAFE_AGENT_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+$")


SectionModel = TypeVar("SectionModel", bound=BaseModel)


class OutboxConfig(BaseModel):
    request_timeout_ms: int
    retry_base_ms: int
    retry_max_ms: int
    retry_factor: float
    storage_key_prefix: str


class DraftsConfig(BaseModel):
    save_debounce_ms: int
    storage_key_prefix: str


MIN_DISPLAY_TIMING_MS = 1
DisplayTimingMs = Annotated[int, Field(ge=MIN_DISPLAY_TIMING_MS)]


class UiConfig(BaseModel):
    poll_ms: DisplayTimingMs
    notes_poll_ms: DisplayTimingMs
    metrics_poll_ms: DisplayTimingMs
    tasks_poll_ms: DisplayTimingMs
    toc_clock_ms: DisplayTimingMs
    search_debounce_ms: DisplayTimingMs
    search_highlight_ms: DisplayTimingMs
    resolve_save_error_visible_ms: DisplayTimingMs
    hand_over_copied_ms: DisplayTimingMs
    hand_over_confirm_ms: DisplayTimingMs
    list_poll_ms: DisplayTimingMs
    scroll_save_delay_ms: DisplayTimingMs
    scroll_restore_delay_ms: DisplayTimingMs


class LivenessConfig(BaseModel):
    silence_timeout_seconds: int


class HandOverConfig(BaseModel):
    timeout_seconds: int


class FaviconConfig(BaseModel):
    max_age_seconds: int


class HistoryConfig(BaseModel):
    max_entries: int
    search_max_matches: int
    search_snippet_radius: int


class SlugConfig(BaseModel):
    max_length: int = Field(ge=1, le=200)


class PublicUrlConfig(BaseModel):
    max_prefix_length: int = Field(ge=1)


class AgentInstructionsConfig(BaseModel):
    max_variants: int = Field(ge=1)
    max_name_length: int = Field(ge=1)
    max_text_length: int = Field(ge=1)
    max_hook_text_length: int = Field(ge=1)


@functools.cache
def _read_config_yaml(config_file: Path) -> dict[str, Any]:
    return yaml.safe_load(config_file.read_text(encoding="utf-8"))


def _config_file() -> Path:
    return Path(os.environ.get("INTERACTIVE_DOCS_CONFIG", str(CODE_DIR / "config.yaml")))


def load_section(config_file: Path, section: str, model: type[SectionModel]) -> SectionModel:
    values = dict(_read_config_yaml(config_file)[section])
    for key in model.model_fields:
        override = os.environ.get(f"INTERACTIVE_DOCS_{section.upper()}_{key.upper()}")
        if override is not None:
            values[key] = override
    return model(**values)


def _load_liveness() -> LivenessConfig:
    section = load_section(_config_file(), "liveness", LivenessConfig)
    legacy = os.environ.get("INTERACTIVE_DOCS_AGENT_SILENCE_TIMEOUT")
    if legacy is not None and os.environ.get("INTERACTIVE_DOCS_LIVENESS_SILENCE_TIMEOUT_SECONDS") is None:
        return section.model_copy(update={"silence_timeout_seconds": int(legacy)})
    return section


class Config(BaseModel):
    """The only place this package reads environment variables (dev-practices.md:
    "never read environment variables directly, all env access goes through
    a config object"). PORT/DATA_DIR below are resolved from this at import
    time -- deliberately NOT from sys.argv, so importing this module (e.g.
    FastAPI's TestClient in a test suite, or `uvicorn interactive_docs.app:app`)
    never depends on argv looking a particular way. The legacy positional
    [port] [directory] CLI args are only applied in app.py's
    `if __name__ == "__main__":` block, overriding these module-level
    defaults before uvicorn starts.
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)
    port: int = 7010
    data_dir: Path = CODE_DIR
    otel_metrics_url: str | None = None
    sensitive: bool = True
    outbox: OutboxConfig = Field(default_factory=lambda: load_section(_config_file(), "outbox", OutboxConfig))
    ui: UiConfig = Field(default_factory=lambda: load_section(_config_file(), "ui", UiConfig))
    drafts: DraftsConfig = Field(default_factory=lambda: load_section(_config_file(), "drafts", DraftsConfig))
    liveness: LivenessConfig = Field(default_factory=lambda: _load_liveness())
    favicon: FaviconConfig = Field(default_factory=lambda: load_section(_config_file(), "favicon", FaviconConfig))
    hand_over: HandOverConfig = Field(default_factory=lambda: load_section(_config_file(), "hand_over", HandOverConfig))
    history: HistoryConfig = Field(default_factory=lambda: load_section(_config_file(), "history", HistoryConfig))
    slug: SlugConfig = Field(default_factory=lambda: load_section(_config_file(), "slug", SlugConfig))
    public_url: PublicUrlConfig = Field(
        default_factory=lambda: load_section(_config_file(), "public_url", PublicUrlConfig)
    )
    agent_instructions: AgentInstructionsConfig = Field(
        default_factory=lambda: load_section(_config_file(), "agent_instructions", AgentInstructionsConfig)
    )


def _load_config() -> Config:
    return Config(
        port=int(os.environ.get("INTERACTIVE_DOCS_PORT", "7010")),
        data_dir=Path(os.environ.get("INTERACTIVE_DOCS_DATA", str(CODE_DIR))).expanduser().resolve(),
        otel_metrics_url=os.environ.get("INTERACTIVE_DOCS_OTEL_METRICS_URL") or None,
        sensitive=os.environ.get("INTERACTIVE_DOCS_SENSITIVE", "1") != "0",
    )


_config = _load_config()
PORT = _config.port
DATA_DIR = _config.data_dir
SENSITIVE = _config.sensitive
OUTBOX = _config.outbox
DRAFTS = _config.drafts
UI = _config.ui
HISTORY = _config.history
FAVICON = _config.favicon
SLUG = _config.slug
PUBLIC_URL = _config.public_url
AGENT_INSTRUCTIONS = _config.agent_instructions
AGENT_SILENCE_TIMEOUT_SECONDS = _config.liveness.silence_timeout_seconds
HAND_OVER_TIMEOUT_SECONDS = _config.hand_over.timeout_seconds
COMMENT_AGENT_STATES = ("received", "working", "answered")
REPORTABLE_COMMENT_STATES = COMMENT_AGENT_STATES[1:]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def now_iso() -> str:
    return utc_now().isoformat(timespec="seconds")


def _comment_state_rank(state: str | None) -> int:
    return COMMENT_AGENT_STATES.index(state) if state in COMMENT_AGENT_STATES else -1


def advance_comment_state(comment: CommentEntry, new_state: str) -> None:
    if _comment_state_rank(new_state) > _comment_state_rank(comment.agent_state):
        comment.agent_state = new_state
        comment.agent_state_ts = now_iso()


# NFKD alone doesn't help Polish "ł"/"Ł" -- it has no compatibility
# decomposition into "l"/"L" plus a combining mark, it's a distinct letter
# that decomposes to itself. Translated by hand before NFKD runs on
# everything else (ó, ą, ę, etc., which do decompose into a base letter
# plus a combining mark that NFKD-then-strip handles correctly).
_SLUG_TRANSLITERATE = str.maketrans({"ł": "l", "Ł": "L"})


def _full_slug(title: str) -> str:
    ascii_title = unicodedata.normalize("NFKD", title.translate(_SLUG_TRANSLITERATE))
    ascii_title = "".join(ch for ch in ascii_title if not unicodedata.combining(ch))
    return re.sub(rf"[^{SLUG_CHARACTERS}]+", "-", ascii_title.lower()).strip("-")


def slugify(title: str) -> str:
    return _full_slug(title)[: SLUG.max_length].strip("-")


def slug_is_shortened(title: str) -> bool:
    return len(_full_slug(title)) > SLUG.max_length


def safe_name(name: str) -> str:
    # Shared traversal guard for both a doc slug and a group slug -- neither
    # may escape DATA_DIR via ".." or "/".
    if not name or "/" in name or "\\" in name or name in (".", ".."):
        raise ValueError("bad slug")
    return name


def resolved_data_dir() -> Path:
    return DATA_DIR.resolve()


def doc_dir(slug: str) -> Path:
    return (DATA_DIR / safe_name(slug)).resolve()


def state_file(slug: str) -> Path:
    return doc_dir(slug) / "state.json"


def comments_file(slug: str) -> Path:
    return doc_dir(slug) / "comments.jsonl"


def doc_listeners_file(slug: str) -> Path:
    return doc_dir(slug) / "listeners.json"


def actions_file(slug: str) -> Path:
    return doc_dir(slug) / "actions.json"


def archived_marker(slug: str) -> Path:
    return doc_dir(slug) / ".archived"


def _read_state_marker(slug: str) -> Path:
    return doc_dir(slug) / "read_state.json"


def _shared_note_proposal_file(slug: str) -> Path:
    return doc_dir(slug) / "shared_note_proposal.json"


def load_shared_note_proposal(slug: str) -> SharedNoteProposal | None:
    # ADR 0041: a sidecar file, never round-tripped through DocState/
    # state.json -- GET /api/state reads this separately and attaches it to
    # the response as a derived field. A missing/corrupt file is treated the
    # same as "no pending proposal", same tolerant shape as load_doc_state.
    try:
        raw = json.loads(_shared_note_proposal_file(slug).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return None
    try:
        return SharedNoteProposal.model_validate(raw)
    except ValidationError:
        return None


def write_shared_note_proposal(slug: str, text: str, proposed_ts: str) -> None:
    _shared_note_proposal_file(slug).write_text(
        SharedNoteProposal(text=text, proposed_ts=proposed_ts).model_dump_json(indent=2),
        encoding="utf-8",
    )


def delete_shared_note_proposal(slug: str) -> None:
    _shared_note_proposal_file(slug).unlink(missing_ok=True)


def load_doc_state(slug: str) -> DocState | None:
    # Shared by every handler that needs a doc's state.json. A missing file,
    # or JSON that parses but doesn't match DocState's schema, come back as
    # None rather than raising, so a malformed-but-present doc is skipped
    # (e.g. in the /api/docs listing) instead of taking the whole hub down.
    #
    # A json.JSONDecodeError is deliberately NOT folded into that same
    # "not found" bucket (see ADR 0046): write_doc_state writes via a
    # temp-file-then-os.replace swap, so once a writer's os.replace has
    # returned, every reader -- in this process or any other, lock or no
    # lock -- sees either the complete old file or the complete new one,
    # never a torn write-in-progress one. A JSONDecodeError here therefore
    # means the file on disk is genuinely malformed, not that a read raced a
    # write; that is a real error and is raised rather than silently
    # mistaken for "this doc doesn't exist". The one caller that must keep
    # listing every *other* doc even if one is corrupt
    # (routes_docs.list_docs) catches JSONDecodeError itself, right at the
    # loop that already documents that per-doc tolerance.
    try:
        raw_text = state_file(slug).read_text(encoding="utf-8")
    except (FileNotFoundError, OSError):
        return None
    raw = json.loads(raw_text)
    try:
        return DocState.model_validate(raw)
    except ValidationError:
        return None


def write_doc_state(slug: str, state: DocState) -> None:
    # Atomic write (ADR 0046): readers never take write_lock (and a second
    # process -- Claude Code's own direct file edits, ADR 0001 -- never
    # takes it at all), so a plain write_text() here could let a concurrent
    # read observe a half-written file. Writing the full content to a temp
    # file in the *same* directory (so the final step stays on one
    # filesystem) and then os.replace()-ing it into place makes the swap
    # atomic: state_file(slug) is always either the complete old content or
    # the complete new content, never a torn one, no matter when a reader
    # looks.
    target_path = state_file(slug)
    payload = state.model_dump_json(indent=2, exclude_none=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=target_path.parent, prefix=f".{target_path.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, target_path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp_name)
        raise


def shared_note_snapshot(slug: str) -> str | None:
    # ADR 0043: read fresh (not cached) at the moment a comments.jsonl line is
    # about to be written, same "read live, don't copy at import time" shape
    # template_version already has. None (the field is then omitted, same
    # `exclude_none`-style convention as template_version) when the doc
    # doesn't load at all or has never had a shared_note set -- never an
    # exception, since every call site here is best-effort tagging of a write
    # that is going to happen regardless.
    state = load_doc_state(slug)
    if state is None or state.shared_note is None:
        return None
    return state.shared_note.text


def load_read_ids(slug: str) -> set[str]:
    f = _read_state_marker(slug)
    if not f.exists():
        return set()
    try:
        raw = json.loads(f.read_text(encoding="utf-8"))
        return set(ReadState.model_validate(raw).read_ids)
    except (json.JSONDecodeError, OSError, ValidationError):
        return set()


def save_read_ids(slug: str, ids: set[str]) -> None:
    with write_lock:
        _read_state_marker(slug).write_text(
            ReadState(read_ids=sorted(ids)).model_dump_json(indent=2), encoding="utf-8"
        )


def last_activity(child: Path) -> float:
    # Most recent of: state.json's own mtime (bumped by every Claude Code edit/reply)
    # and comments.jsonl's mtime (appended to on every browser comment) -- whichever
    # the doc was touched through more recently. Falls back to the dir's own mtime
    # for a doc with neither yet (shouldn't happen, but cheap to be safe).
    times = [child.stat().st_mtime]
    for name in ("state.json", "comments.jsonl"):
        f = child / name
        if f.exists():
            times.append(f.stat().st_mtime)
    return max(times)


def read_comments_lines(slug: str) -> list[dict[str, Any]]:
    # Every line of a doc's comments.jsonl, parsed, in file order -- shared by
    # GET /api/comments (ADR 0029) with whatever `tail -F` on the same file
    # already streams line-by-line. A missing file (a doc with no comments
    # yet) is an empty list, not an error -- doc existence is checked
    # separately by the caller. A line that fails to parse as JSON, or
    # doesn't even have an `id`, is skipped, same per-entry tolerance as the
    # rest of this module (see CommentLine in models.py).
    path = comments_file(slug)
    if not path.exists():
        return []
    lines: list[dict[str, Any]] = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        raw_line = raw_line.strip()
        if not raw_line:
            continue
        try:
            parsed = json.loads(raw_line)
        except json.JSONDecodeError:
            continue
        try:
            lines.append(CommentLine.model_validate(parsed).model_dump())
        except ValidationError:
            continue
    return lines


def _agents_dir() -> Path:
    return DATA_DIR / "_agents"


def _read_metrics_lines(slug: str) -> list[dict[str, Any]]:
    # Every metric/error line tagged with this doc, across every agent's own
    # <DATA_DIR>/_agents/<agent_id>/metrics.jsonl (ADR 0027) -- shared by
    # GET /api/metrics with whatever scripts/collect_metrics.py already
    # appends. agent_id itself isn't trusted from the line's own content
    # (an error record doesn't carry one) -- it's always the directory the
    # line was read from. `_agents/_collector/` (the per-doc version cursor,
    # not an agent) is skipped, same as any other leading-underscore dir.
    agents_dir = _agents_dir()
    if not agents_dir.exists():
        return []
    lines: list[dict[str, Any]] = []
    for agent_dir in sorted(agents_dir.iterdir()):
        if not agent_dir.is_dir() or agent_dir.name.startswith("_"):
            continue
        metrics_file = agent_dir / "metrics.jsonl"
        if not metrics_file.exists():
            continue
        for raw_line in metrics_file.read_text(encoding="utf-8").splitlines():
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                parsed = json.loads(raw_line)
            except json.JSONDecodeError:
                continue
            if not isinstance(parsed, dict) or parsed.get("doc") != slug:
                continue
            parsed.setdefault("agent_id", agent_dir.name)
            try:
                lines.append(MetricsLine.model_validate(parsed).model_dump())
            except ValidationError:
                continue
    return lines


def _avg(values: list[int]) -> float | None:
    return round(sum(values) / len(values), 1) if values else None


def metrics_summary(slug: str) -> MetricsSummary:
    # Builds GET /api/metrics' whole response (ADR 0027): regroups
    # _read_metrics_lines' flat, doc-filtered list by agent_id, then
    # computes each agent's own latest/avg/total, plus one doc-wide
    # aggregate across every agent. agent_id is always present -- set by
    # _read_metrics_lines itself from the file a line came from.
    by_agent: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for line in _read_metrics_lines(slug):
        bucket = by_agent.setdefault(line["agent_id"], {"metrics": [], "errors": []})
        if line.get("type") == "metric":
            bucket["metrics"].append(line)
        elif line.get("type") == "error":
            bucket["errors"].append(line)

    agents: dict[str, AgentMetricsSummary] = {}
    all_ack: list[int] = []
    all_final: list[int] = []
    total_metric_count = 0
    total_error_count = 0
    total_tokens = 0
    for agent_id, bucket in by_agent.items():
        metrics = bucket["metrics"]  # file append order == chronological
        ack_values = [m["ack_latency_ms"] for m in metrics if isinstance(m.get("ack_latency_ms"), int)]
        final_values = [m["final_latency_ms"] for m in metrics if isinstance(m.get("final_latency_ms"), int)]
        agent_tokens = sum(
            m["tokens"]["total_tokens"]
            for m in metrics
            if isinstance(m.get("tokens"), dict) and isinstance(m["tokens"].get("total_tokens"), int)
        )
        agents[agent_id] = AgentMetricsSummary(
            latest=metrics[-1] if metrics else None,
            metric_count=len(metrics),
            ack_latency_ms=LatencyStats(latest=ack_values[-1] if ack_values else None, avg=_avg(ack_values)),
            final_latency_ms=LatencyStats(
                latest=final_values[-1] if final_values else None, avg=_avg(final_values)
            ),
            total_tokens=agent_tokens,
            errors=bucket["errors"],
        )
        all_ack.extend(ack_values)
        all_final.extend(final_values)
        total_metric_count += len(metrics)
        total_error_count += len(bucket["errors"])
        total_tokens += agent_tokens

    return MetricsSummary(
        doc=slug,
        agents=agents,
        aggregate=MetricsAggregate(
            metric_count=total_metric_count,
            error_count=total_error_count,
            ack_latency_ms_avg=_avg(all_ack),
            final_latency_ms_avg=_avg(all_final),
            total_tokens=total_tokens,
        ),
    )


def _latest_comment_ts(state: DocState) -> datetime | None:
    # Same best-effort "which comment was this reacting to" anchor
    # scripts/collect_metrics.py's own _latest_comment_ts uses (ADR 0027):
    # the max `ts` across every section/item/tab's own `comments` array.
    best: datetime | None = None
    for section in state.sections:
        for target in _walk_targets(section):
            for comment in target.comments:
                if comment.ts is None:
                    continue
                try:
                    dt = datetime.fromisoformat(comment.ts)
                except ValueError:
                    continue
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                if best is None or dt > best:
                    best = dt
    return best


def token_usage_source() -> TokenUsageSource | None:
    # ADR 0032: the one concrete TokenUsageSource today is OTel-backed, read
    # at call time (not cached at import) so a test or a not-yet-provisioned
    # deployment can leave this unset and simply get no token data, the same
    # "accepted gap" treatment as any other undetectable value. Unset by
    # default -- nothing stands up or points at a VictoriaMetrics backend
    # until that's actually running.
    base_url = _config.otel_metrics_url
    if base_url is None:
        return None
    return OTelTokenUsageSource(base_url)


def cache_creation_series(agent_id: str, window_minutes: int = 60) -> list[dict[str, float]]:
    # Backs GET /api/metrics/cache-creation-series: per-minute cache-creation
    # token usage for one agent card's own agent_id (== VictoriaMetrics
    # `session.id`, ADR 0011), over a fixed trailing window. Same
    # best-effort treatment as `token_usage_source` itself -- no configured
    # or reachable backend just means an empty series, never an error.
    source = token_usage_source()
    if source is None:
        return []
    end = datetime.now(timezone.utc)
    start = end - timedelta(minutes=window_minutes)
    return [point.as_dict() for point in source.cache_creation_series(agent_id, start, end)]


def record_agent_write_metric(doc: str, state: DocState, agent_id: str | None) -> None:
    safe_agent_id = agent_id if agent_id is not None and _SAFE_AGENT_ID_RE.match(agent_id) else None
    if safe_agent_id is None:
        return
    comment_dt = _latest_comment_ts(state)
    if comment_dt is None:
        return
    now = datetime.now(timezone.utc)
    latency_ms = round((now - comment_dt).total_seconds() * 1000)
    metrics_file = _agents_dir() / safe_agent_id / "metrics.jsonl"
    metrics_file.parent.mkdir(parents=True, exist_ok=True)
    line: dict[str, Any] = {
        "type": "metric",
        "doc": doc,
        "agent_id": safe_agent_id,
        "ts": now.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "source": "api",
        "ack_latency_ms": latency_ms,
        "final_latency_ms": latency_ms,
    }
    source = token_usage_source()
    if source is not None:
        usage = source.usage_for_session(safe_agent_id, comment_dt, now)
        if usage is not None:
            line["tokens"] = usage.as_dict()
    with _metrics_write_lock, metrics_file.open("a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")


def read_listeners(slug: str) -> list[dict[str, Any]]:
    listeners_file = doc_listeners_file(slug)
    if not listeners_file.exists():
        return []
    try:
        raw = json.loads(listeners_file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    listeners: list[dict[str, Any]] = []
    for entry in raw if isinstance(raw, list) else []:
        try:
            listeners.append(ListenerEntry.model_validate(entry).model_dump())
        except ValidationError:
            continue
    return listeners


def _parse_timestamp(value: str | None) -> datetime | None:
    if value is None or value == "":
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _listener_view(entry: dict[str, Any]) -> dict[str, Any]:
    last_heard = _parse_timestamp(entry.get("last_seen")) or _parse_timestamp(entry.get("registered_at"))
    view = {
        "agent_id": entry["agent_id"],
        "registered_at": entry.get("registered_at"),
        "last_seen": entry.get("last_seen"),
        "silent": True,
        "silent_seconds": None,
    }
    if last_heard is None:
        return view
    elapsed = max(0, int((utc_now() - last_heard).total_seconds()))
    view["silent"] = elapsed > AGENT_SILENCE_TIMEOUT_SECONDS
    view["silent_seconds"] = elapsed if view["silent"] else None
    return view


def read_listener_views(slug: str) -> list[dict[str, Any]]:
    return [_listener_view(entry) for entry in read_listeners(slug)]


def agent_silent_seconds(views: list[dict[str, Any]]) -> int | None:
    durations: list[int] = []
    for view in views:
        if not view["silent"] or view["silent_seconds"] is None:
            return None
        durations.append(view["silent_seconds"])
    return min(durations) if durations else None


STANDARD_TAGS = ("done", "in-progress", "waiting-for-reply")
WORK_STATUSES = ("not_started", "queued", "in_progress", "finished")


def tag_counts(state: DocState) -> dict[str, int]:
    # Tags live on top-level sections only (not items/tabs) -- a free-text
    # list, but these three are the suggested/standard ones the hub's doc
    # list summarizes counts for. Matched case-insensitively, exact text only.
    counts = {tag: 0 for tag in STANDARD_TAGS}
    for section in state.sections:
        for tag in section.tags or []:
            norm = str(tag).strip().lower()
            if norm in counts:
                counts[norm] += 1
    return counts


def work_status_counts(state: DocState) -> dict[str, int]:
    # implementation_status lives on any target -- a section, item, or tab
    # pane (see _walk_targets) -- unlike tags, which are section-only. Fixed
    # four-value enum (doc.html's IMPLEMENTATION_STATUS), counted exactly,
    # no normalization needed since only the agent ever writes this field.
    counts = {status: 0 for status in WORK_STATUSES}
    for section in state.sections:
        for target in _walk_targets(section):
            status = target.implementation_status
            if status in counts:
                counts[status] += 1
    return counts


def _walk_targets(node: DocTarget) -> Iterator[DocTarget]:
    # Every commentable thing in a doc -- a section, and (recursively) its
    # items and/or tab panes, and their own nested items.
    yield node
    for item in node.items or []:
        yield from _walk_targets(item)
    for tab in node.tabs or []:
        yield from _walk_targets(tab)


def find_target(state: DocState, section_id: str) -> DocTarget | None:
    # Recursive lookup by id across every section/item/tab (see _walk_targets)
    # -- used by /api/reply (ADR 0028) to find the node a reply targets,
    # wherever it's nested.
    for section in state.sections:
        for target in _walk_targets(section):
            if target.id == section_id:
                return target
    return None


def collect_all_ids(state: DocState) -> set[str]:
    # Every id anywhere in a doc -- every top-level section plus every
    # nested item/tab, recursively (see _walk_targets). Used by
    # /api/section and /api/item (ADR 0030) to dedupe a server-generated id
    # document-wide, not just against direct siblings -- the same discipline
    # SKILL.md already documents by hand for a browser-created section/item.
    ids: set[str] = set()
    for section in state.sections:
        for target in _walk_targets(section):
            ids.add(target.id)
    return ids


# Reserved id/title for the shared-note UI's anchor section (ADR 0036) --
# the single source of truth for both routes_docs.py (creates it on every new
# doc) and routes_comments.py (POST /api/shared-note/section, the backfill
# path for docs created before this), neither of which may depend on the
# other.
SHARED_NOTE_SECTION_ID = "notatka-wspolna"
SHARED_NOTE_SECTION_TITLE = "Notatka wspólna"
GENERAL_SECTION_ID = "general"
ARTIFACTS_SECTION_ID = "artifacts"
UNRESOLVABLE_SECTION_IDS = frozenset({GENERAL_SECTION_ID, ARTIFACTS_SECTION_ID, SHARED_NOTE_SECTION_ID})


def unique_slug(base_slug: str, existing_ids: set[str]) -> str:
    # Shared by /api/section and /api/item (ADR 0030): append -2, -3, ...
    # until unique, same collision-handling shape as create_doc's own doc-slug
    # dedupe in routes_docs.py, just against a doc's node ids instead of
    # sibling doc directories.
    if base_slug not in existing_ids:
        return base_slug
    n = 2
    while f"{base_slug}-{n}" in existing_ids:
        n += 1
    return f"{base_slug}-{n}"


def collect_reply_ids(state: DocState) -> set[str]:
    # Every reply id anywhere in a doc, used to compute what's unread (see
    # read_state.json above). A reply predating the id field, or one from a
    # doc using an older "replies": ["just a string", ...] shape, has no id
    # and is silently excluded -- it can never be marked read or unread.
    ids: set[str] = set()
    for section in state.sections:
        for target in _walk_targets(section):
            for reply in target.replies:
                if isinstance(reply, ReplyEntry) and reply.id is not None:
                    ids.add(reply.id)
    return ids


def top_level_section_containing(state: DocState, target_id: str) -> DocTarget | None:
    for section in state.sections:
        if any(target.id == target_id for target in _walk_targets(section)):
            return section
    return None


def reopen_resolved_section_on_agent_reply(state: DocState, target_id: str) -> None:
    section = top_level_section_containing(state, target_id)
    if section is not None and section.resolved is True:
        section.resolved = False
        section.resolved_ts = now_iso()


class UnknownDocError(LookupError):
    pass


class UnknownSectionError(LookupError):
    pass


class ReservedSectionError(ValueError):
    pass


def rewrite_section_html(doc: str, section_id: str, html: str, agent_id: str | None) -> None:
    """ADR 0048."""
    if section_id == SHARED_NOTE_SECTION_ID:
        raise ReservedSectionError(section_id)
    with write_lock:
        state = load_doc_state(doc)
        if state is None:
            raise UnknownDocError(doc)
        target = find_target(state, section_id)
        if target is None:
            raise UnknownSectionError(section_id)
        if (target.html or "") == html:
            return
        written_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if bool(target.html):
            snapshot = HistoryEntry(html=target.html, ts=target.html_ts or written_at, author=target.html_author)
            history = [*(target.history or []), snapshot]
            limit = HISTORY.max_entries
            target.history = history[-limit:] if limit > 0 else history
        target.html = html
        target.html_author = agent_id
        target.html_ts = written_at
        state.version = (state.version or 0) + 1
        write_doc_state(doc, state)
    record_agent_write_metric(doc, state, agent_id)


def doc_targets(doc: str) -> list[DocTarget] | None:
    state = load_doc_state(doc)
    if state is None:
        return None
    return [target for section in state.sections for target in _walk_targets(section)]


def unlanded_comments(doc: str) -> list[UnlandedComment]:
    state = load_doc_state(doc)
    landed = {
        comment.id
        for section in (state.sections if state else [])
        for target in _walk_targets(section)
        for comment in target.comments
    }
    return [
        UnlandedComment(id=line["id"], section_id=line["section_id"], text=line["text"], ts=line.get("ts"))
        for line in read_comments_lines(doc)
        if "type" not in line
        and isinstance(line.get("text"), str)
        and isinstance(line.get("section_id"), str)
        and line["id"] not in landed
    ]


def comment_exists(slug: str, comment_id: str) -> bool:
    return any(line.get("id") == comment_id for line in read_comments_lines(slug))


def set_section_resolved(doc: str, section_id: str, resolved: bool) -> None:
    if section_id in UNRESOLVABLE_SECTION_IDS:
        raise ReservedSectionError(section_id)
    with write_lock:
        state = load_doc_state(doc)
        if state is None:
            raise UnknownDocError(doc)
        section = next((candidate for candidate in state.sections if candidate.id == section_id), None)
        if section is None:
            raise UnknownSectionError(section_id)
        section.resolved = resolved
        section.resolved_ts = now_iso()
        state.version = (state.version or 0) + 1
        write_doc_state(doc, state)
