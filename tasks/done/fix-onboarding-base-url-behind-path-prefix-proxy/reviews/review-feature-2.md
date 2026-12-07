# Feature review 2 - fix-onboarding-base-url-behind-path-prefix-proxy (ec555a8)

Verdict: APPROVED

Round 1 findings:
1. (medium, validation) FIXED. `path_prefix` accepts only segments of `A-Za-z0-9._~-`, rejects dot-only segments, collapses empty segments, and returns "" (header ignored) on any bad segment. 10 hostile values are tested on both `/api/onboarding` and `/api/agents.md`; each must give output equal to the no-header output.
2. (low, agents.md test) FIXED. `test_adr_0056_agents_md_replaces_the_hardcoded_addresses_behind_a_prefix` checks `localhost:7010` and `127.0.0.1:7010` are gone and `testserver/coop` is present.
3. (info) unchanged, fine.
4. (info) no real proxy test: still acceptable.

Own probes (`public_base_url`, origin `http://h:1`): `/a, /b`, `/%2e%2e`, `/%2E%2E/x`, `\evil`, unicode (e-acute, fullwidth, Arabic digits), NUL, tab, newline, leading space, `/a;b`, `/a:b`, `/...`, `/a/./b` all give `http://h:1` (ignored). `/a//b` -> `/a/b`, `/coop/` -> `/coop`, `/.hidden` -> `/.hidden`. Repeated header: first value is used (Starlette `.get`), still validated. Output is always the real origin plus a clean path.

Notes (not blocking):
- (low) No length cap: a 10 KB prefix of valid segments is accepted. Only the header sender can see it; the proxy is trusted for the header. Optional.
- Docs in sync: coop-api.md, architecture.md, CONTEXT.md term "Path prefix" (round 1 item), tach.toml.

Tests: `pytest --ignore=tests/ui` 525 passed, 7 failed (test_token_usage, sandbox noise); `scripts` 150 passed, 1 failed (free_port bind, sandbox); `scripts/bridges` 112 passed; `tach check` OK.
Mutants (each run twice, same result both times; all killed): validation removed (20 fail), dot-only check removed (4), slash collapse removed (6), agents.md ignores prefix (2), regex allows `:` (2).
UI: N/A.
