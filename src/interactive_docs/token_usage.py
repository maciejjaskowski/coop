"""TokenUsageSource abstraction (ADR 0032): per-response token usage is read
through this interface rather than any one source's own format being
hardcoded into storage.py or scripts/collect_metrics.py. The one concrete
implementation today, OTelTokenUsageSource, reads Claude Code's own native
OpenTelemetry export (`claude_code.token.usage`, tagged by `session.id` --
this project's own `agent_id`) from a VictoriaMetrics backend over its PromQL
HTTP API. A future swap to a different source or agent only means a new
class here, not a change to either caller's own logic.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass
class TokenUsage:
    """One session's token usage over a queried time window. Mirrors the
    four counters scripts/collect_metrics.py's own transcript-based
    `_token_usage_between` used to produce, so existing `tokens` consumers
    (GET /api/metrics, the statystyki ToC widget) don't need to change
    shape."""

    input_tokens: int
    output_tokens: int
    cache_read_input_tokens: int
    cache_creation_input_tokens: int

    def as_dict(self) -> dict[str, int]:
        return {
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cache_read_input_tokens": self.cache_read_input_tokens,
            "cache_creation_input_tokens": self.cache_creation_input_tokens,
            "total_tokens": (
                self.input_tokens + self.output_tokens
                + self.cache_read_input_tokens + self.cache_creation_input_tokens
            ),
        }


@dataclass
class TimeSeriesPoint:
    """One `(ts, value)` sample of a time series, e.g. one minute's
    cache-creation token increase for a single session."""

    ts: float
    value: float

    def as_dict(self) -> dict[str, float]:
        return {"ts": self.ts, "value": self.value}


class TokenUsageSource(Protocol):
    def usage_for_session(
        self, session_id: str, start: datetime, end: datetime
    ) -> TokenUsage | None:
        """Token usage for `session_id` between `start` and `end`, or None
        if the source has nothing for that session/window -- treated by
        every caller the same as "tokens unknown", not an error."""
        ...

    def cache_creation_series(
        self, session_id: str, start: datetime, end: datetime, step_seconds: int = 60
    ) -> list[TimeSeriesPoint]:
        """Per-minute cache-creation token usage for `session_id` between
        `start` and `end`, for charting -- unlike `usage_for_session`, this
        is a series, not one summed scalar. Empty list (not an error) if the
        source has nothing for that session/window."""
        ...


_OTEL_TOKEN_TYPES = ("input", "output", "cacheRead", "cacheCreation")


def _no_proxy_opener() -> urllib.request.OpenerDirector:
    # Built fresh per call (cheap -- no connection opened here) rather than
    # cached at import time, so a test's own monkeypatched env doesn't need
    # a module reload to take effect.
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


class OTelTokenUsageSource:
    """Reads the `claude_code.token.usage` OTel metric from a VictoriaMetrics
    backend's PromQL `/api/v1/query` endpoint (ADR 0032). `base_url` is the
    VictoriaMetrics base (e.g. `http://127.0.0.1:8428`); unreachable or
    empty is treated as "no data" (None), the same as any other
    TokenUsageSource gap -- this is read-only, best-effort telemetry, never
    load-bearing for a request to succeed.
    """

    def __init__(self, base_url: str, timeout: float = 5.0) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout

    def usage_for_session(
        self, session_id: str, start: datetime, end: datetime
    ) -> TokenUsage | None:
        range_seconds = max(1, round((end - start).total_seconds()))
        totals: dict[str, float] = {}
        for token_type in _OTEL_TOKEN_TYPES:
            value = self._sum_increase(session_id, token_type, end, range_seconds)
            if value is not None:
                totals[token_type] = value
        if not totals:
            return None
        return TokenUsage(
            input_tokens=round(totals.get("input", 0)),
            output_tokens=round(totals.get("output", 0)),
            cache_read_input_tokens=round(totals.get("cacheRead", 0)),
            cache_creation_input_tokens=round(totals.get("cacheCreation", 0)),
        )

    def _sum_increase(
        self, session_id: str, token_type: str, end: datetime, range_seconds: int
    ) -> float | None:
        query = (
            "sum(increase(claude_code.token.usage"
            f'{{session.id="{session_id}",type="{token_type}"}}[{range_seconds}s]))'
        )
        params = urllib.parse.urlencode({"query": query, "time": f"{end.timestamp():.6f}"})
        url = f"{self._base_url}/api/v1/query?{params}"
        try:
            # VictoriaMetrics is a local/internal service -- never routed
            # through this environment's own corporate HTTP(S) proxy, whose
            # `no_proxy` CIDR entries (e.g. "127.0.0.0/8") Python's own
            # proxy_bypass check doesn't understand as anything but a literal
            # hostname suffix.
            with _no_proxy_opener().open(url, timeout=self._timeout) as resp:
                payload = json.loads(resp.read())
        except (OSError, urllib.error.URLError, ValueError):
            return None
        result = ((payload.get("data") or {}).get("result")) or []
        if not result:
            return None
        try:
            return float(result[0]["value"][1])
        except (KeyError, IndexError, ValueError, TypeError):
            return None

    def cache_creation_series(
        self, session_id: str, start: datetime, end: datetime, step_seconds: int = 60
    ) -> list[TimeSeriesPoint]:
        # `query_source="main"` (unlike `_sum_increase` above, which has no
        # such filter) excludes a session's own sub-agent calls from this
        # per-minute chart -- confirmed against a live VictoriaMetrics
        # instance as the shape the "statystyki" dashboard chart wants.
        query = (
            "increase(claude_code.token.usage"
            f'{{session.id="{session_id}",query_source="main",type="cacheCreation"}}[1m])'
        )
        params = urllib.parse.urlencode(
            {
                "query": query,
                "start": f"{start.timestamp():.6f}",
                "end": f"{end.timestamp():.6f}",
                "step": f"{step_seconds}s",
            }
        )
        url = f"{self._base_url}/api/v1/query_range?{params}"
        try:
            # See `_sum_increase`'s own comment: VictoriaMetrics is local,
            # never routed through this environment's own proxy.
            with _no_proxy_opener().open(url, timeout=self._timeout) as resp:
                payload = json.loads(resp.read())
        except (OSError, urllib.error.URLError, ValueError):
            return []
        result = ((payload.get("data") or {}).get("result")) or []
        if not result:
            return []
        try:
            values = result[0]["values"]
            return [TimeSeriesPoint(ts=float(ts), value=float(value)) for ts, value in values]
        except (KeyError, IndexError, ValueError, TypeError):
            return []
