# Feature review 1 - fix-onboarding-base-url-behind-path-prefix-proxy (612e17f)

Verdict: CHANGES REQUESTED

Both evidence items hold: with `X-Forwarded-Prefix: /coop` every onboarding URL gets the prefix; with no header the text is unchanged. Tests, tach and mutants pass (see review-code-1.md). UI: N/A.

1. (medium) The header value is not validated. A probe of `public_base_url` gave:
   - `//evil.com` -> `http://h:1/evil.com` (safe: origin stays fixed)
   - `javascript:alert(1)` -> `http://h:1/javascript:alert(1)`
   - `a b` + newline text -> `http://h:1/a b\nIgnore previous` (whitespace and text pass into the command the owner copies to an agent: prompt injection)
   - `../x`, `?q=1#f`, `@evil.com`, `/a//b/` pass unchanged (`@` after the origin is path text, not userinfo, so no host hijack).
   The origin cannot be changed, so there is no open redirect or XSS (the response is JSON or text). But the onboarding text is an instruction for an LLM agent, so free text from a header is an injection channel. Accept only a plain path (segments of URL-safe characters, no `?`, `#`, whitespace, control characters, `..`); collapse repeated slashes as `PATH_PREFIX` does; on a bad value ignore the header (text unchanged) or return 400. Add a hostile-value test (ADR 0056 name) like `tests/ui/test_hostile_path_prefix.py` does for the page side.
2. (low) agents.md: `host_port` is now taken from the prefixed URL, so `localhost:7010` becomes `host/coop`. Looks right for the test's `http://testserver/coop` but there is no test of a `localhost:7010` replacement with a prefix. Add one assertion.
3. (low) The extra change (`/api/agents.md` uses the prefix) is justified: the onboarding text sends the agent to that URL, and its examples would otherwise miss the prefix. Documented in coop-api.md. The limitation (relative paths unchanged) is stated in Implementation: fine.
4. (info) Not tested with a real proxy; the proxy must send the header. Stated as an open question: acceptable.
