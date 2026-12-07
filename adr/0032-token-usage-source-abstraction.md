# 0032. Token usage is read through a TokenUsageSource abstraction, not hardcoded transcript scanning

Status: Accepted

Implementation status: Being implemented.

## Context

Two separate gaps in token-usage reporting were raised in the same doc
thread ("statystyki"):

1. [0027](0027-polling-metrics-collector-no-hub-hook.md)'s collector reads
   token counts by scanning a reacting agent's own session transcript for
   `assistant` entries' `usage` fields, between the doc's latest comment and
   the matching write. This hardcodes one specific source (Claude Code's own
   on-disk transcript format) directly into `collect_metrics.py`'s own logic.
2. [0031](0031-api-endpoints-record-metrics-synchronously.md) explicitly
   could not record token counts at all for a reply made through
   `POST /api/reply`/`/api/section`/`/api/item`, since the server has no
   access to the calling agent's own transcript at request time — only that
   agent's own process does.

Separately, Claude Code has native OpenTelemetry support
(`CLAUDE_CODE_ENABLE_TELEMETRY=1` + `OTEL_METRICS_EXPORTER=otlp`), emitting a
`claude_code.token.usage` metric (input/output/cacheRead/cacheCreation
counters) tagged by `session.id` — the same value this project already uses
as `agent_id` ([0011](0011-listener-registration-asymmetry.md)). Queried from
an OTLP-ingesting backend (VictoriaMetrics, over its PromQL
`/api/v1/query` HTTP endpoint), this is a source of token data keyed purely
by `agent_id` and a time range — independent of whether the agent that
produced it ever touched `state.json` directly, delegated to a sub-agent, or
called an API endpoint. It resolves gap 2 above directly, and could also
replace the transcript-scan mechanism for gap 1, in one shared code path.

The user's explicit requirement: don't hardcode "we read Claude Code's own
transcript/OTel data" directly into the metrics pipeline. Put it behind an
abstraction, so a future swap to a different source (a different agent, a
different telemetry backend) only means a new implementation of that
abstraction, not a change to `collect_metrics.py` or `storage.py`'s own
logic.

Standing up the OTel-emitting env vars and a VictoriaMetrics/VictoriaLogs
backend to actually receive this data is a separate, machine-wide
infrastructure decision outside this ADR's scope (open as of this writing —
see the "statystyki" doc thread) — this ADR only concerns the shape of the
read path once such a backend exists.

## Decision

A `TokenUsageSource` protocol is added
(`src/interactive_docs/token_usage.py`):

```python
class TokenUsageSource(Protocol):
    def usage_for_session(
        self, session_id: str, start: datetime, end: datetime
    ) -> TokenUsage | None: ...
```

`TokenUsage` carries the same four counters (`input_tokens`,
`output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens`)
[0027](0027-polling-metrics-collector-no-hub-hook.md)'s transcript-based
reading already produced, so existing consumers of a metrics line's
`tokens` field (`GET /api/metrics`, the statystyki ToC widget) see no shape
change.

**One concrete implementation for now**: `OTelTokenUsageSource`, querying a
configured VictoriaMetrics base URL's `/api/v1/query` PromQL endpoint for
`sum(increase(claude_code_token_usage_tokens_total{session_id="<agent_id>",
type="<input|output|cacheRead|cacheCreation>"}[<range>s]))`, keyed by
`session_id` (== `agent_id`) and the caller's own `start`/`end` window.
Configured via `INTERACTIVE_DOCS_OTEL_METRICS_URL`
(`storage.Config.otel_metrics_url`, read the same way every other env-backed
setting in `storage.py` already is — never read directly by business logic).
Unset, unreachable, or empty-result is treated as "no data" (`None`) — the
same best-effort, non-blocking treatment every other undetectable metric
value already gets in this pipeline, never an error that could affect the
request or run it's part of.

**Both existing paths use the same source, not two different mechanisms:**

- `storage.record_agent_write_metric`
  ([0031](0031-api-endpoints-record-metrics-synchronously.md)) now looks up
  `tokens` via `token_usage_source()` over the same
  `comment_dt` → `now` window it already uses for latency, and includes it
  in the recorded line when available. This resolves
  [0031](0031-api-endpoints-record-metrics-synchronously.md)'s own
  "token counts ... not recorded by this path" caveat for the general case —
  [0031](0031-api-endpoints-record-metrics-synchronously.md) is partially
  superseded on that one point; its latency mechanism and its explicit
  omission of `compressed_since_last` are unchanged.
- `scripts/collect_metrics.py`'s own `_process_doc` now looks up `tokens`
  the same way, via the same `TokenUsageSource`, over the same
  `comment_dt` → `write_times[-1]` window it already computed — replacing
  its previous direct transcript-`usage`-field scan
  (`_token_usage_between`, removed). `compressed_since_last` is unaffected:
  that detection stays transcript-based, since it isn't a token-usage
  question and OTel's `claude_code.api_request` events don't carry it.

## Consequences

- One abstraction, one implementation, used identically by both the
  transcript-scan path and the API-synchronous path — a future second
  `TokenUsageSource` (a different backend, a different agent) is a new class
  plus a config switch, not a change to either caller.
- Until a VictoriaMetrics backend is actually provisioned and
  `INTERACTIVE_DOCS_OTEL_METRICS_URL` is set (both still open,
  machine-wide decisions, not part of this ADR), **no metrics line records
  `tokens` at all** — not even for a direct `state.json` edit, where
  transcript-based reading used to work without any extra infrastructure.
  This is an accepted, deliberate regression in exchange for a single
  shared mechanism, not an oversight: the alternative (keeping the old
  transcript scan as a second implementation "just in case") is exactly the
  two-mechanisms situation this decision exists to avoid.
- `OTelTokenUsageSource` makes an HTTP call per token type per recorded
  line (four `GET`s) — acceptable for `collect_metrics.py`'s own 5-minute
  cadence and for one synchronous API reply, but not something to call in a
  tight loop.
