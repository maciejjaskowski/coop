# 0042. A dedicated endpoint exposes per-minute cache-creation token usage as a time series, not just a summed scalar

Status: Accepted

Extends: [0032](0032-token-usage-source-abstraction.md)

## Context

[0032](0032-token-usage-source-abstraction.md)'s `TokenUsageSource.usage_for_session`
answers "how many tokens, total, over this window" — one scalar per token
type, summed. The per-doc dashboard's agent cards want a chart instead: how
cache-creation usage moves minute to minute for one listening agent, not
just its running total. A summed scalar can't drive that chart; it needs a
series of `(timestamp, value)` points.

The VictoriaMetrics backend [0032](0032-token-usage-source-abstraction.md)
already queries supports this directly via its PromQL `/api/v1/query_range`
endpoint (`/api/v1/query` only ever returns one point in time). The agent
identity the chart is keyed by is the same `agent_id` already shown on each
dashboard card, which per
[0011](0011-listener-registration-asymmetry.md) already equals the backend's
`session.id` label value — no new identity mapping is needed.

## Decision

`TokenUsageSource` (`src/interactive_docs/token_usage.py`) gains a second
method alongside `usage_for_session`:

```python
def cache_creation_series(
    self, session_id: str, start: datetime, end: datetime, step_seconds: int = 60
) -> list[TimeSeriesPoint]: ...
```

`TimeSeriesPoint` is a plain `(ts, value)` pair, mirroring `TokenUsage`'s own
dataclass style. Empty list — never an exception — for an unreachable,
unconfigured, or empty-result backend, the same best-effort treatment
[0032](0032-token-usage-source-abstraction.md) already gives every other
OTel-sourced value.

`OTelTokenUsageSource`'s implementation queries `/api/v1/query_range` with:

```
increase(claude_code.token.usage{session.id="<id>",query_source="main",type="cacheCreation"}[1m])
```

`query_source="main"` is a filter `usage_for_session`'s own queries don't
have: it excludes an agent's own sub-agent calls from this specific chart,
confirmed against a live VictoriaMetrics instance as the shape the
dashboard chart needs. This is scoped to `cache_creation_series` only —
`usage_for_session`'s existing totals are unchanged.

A new read-only route, `GET /api/metrics/cache-creation-series?doc=<slug>&agent_id=<id>`,
reuses `storage._token_usage_source()`
([0032](0032-token-usage-source-abstraction.md)'s existing config-backed
lookup — no new "where's VictoriaMetrics" logic) and a fixed trailing
one-hour window. Response shape:

```json
{"agent_id": "agent-a", "points": [{"ts": 1700000000.0, "value": 5.0}, ...]}
```

404 for an unknown `doc`, 400 for a missing `agent_id`; otherwise always 200
with `points: []` when there is nothing to chart yet (no configured
backend, backend unreachable, or no data for that session) — never a 500,
since this is read-only, best-effort telemetry, same as
[0032](0032-token-usage-source-abstraction.md)'s wider philosophy.

## Consequences

- The dashboard's per-agent chart has one endpoint to call per card, keyed
  by the same `agent_id` the card is already keyed by.
- A future second `TokenUsageSource` implementation must implement
  `cache_creation_series` too, not just `usage_for_session` — a small
  widening of the abstraction's surface, traded for not inventing a
  second, parallel protocol just for series data.
- `query_source="main"`'s omission from `usage_for_session`'s own queries
  is now an intentional, documented asymmetry between the two methods, not
  an oversight — a future reader comparing the two queries should expect
  this difference.
