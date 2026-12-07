# Code review 1: tighten-html-accept-match-in-unknown-route-404 (commit 7b94647)

- Comments in code: none added. Naming fits (`accepts_html`, `is_api_path`, `accept_quality`).
- Magic constants: all literals are named module constants (`API_ROOT_SEGMENT`, `ACCEPT_*`, `DEFAULT_ACCEPT_QUALITY`). They sit in the module, not config.yaml, consistent with neighboring `NOT_FOUND_*` / `HTML_MEDIA_TYPE`; protocol tokens are not deploy settings. One source for "api" now shared by `RESERVED_SLUGS` and the prefix: done.
- Docs: `agents/coop-api.md` in sync. `agents/architecture.md` has no flag for this; no change needed.
- Private cross-module imports: none added.
- XSS/escaping: the 404 page is static `_template/not-found.html`; no request data reflected. No risk.
- Header robustness: verified `q=abc`, `q=1.5`, `q=-1`, `q=nan`, `q=inf`, `q=`, spaces around `=`, uppercase `Q`, repeated `q`, empty ranges, 5 MB header. No exceptions (ValueError caught; nan compares False). Linear time.
- Test file name: `test_style_404_for_other_unknown_slug_routes.py` is pre-existing naming; non-blocking.
- Test code: constants named, no comments.

Non-blocking suggestions:
1. `q=inf` is accepted as positive; harmless. Optional: reject non-finite values.
2. Add a parametrized test for q edge cases to pin behavior.

APPROVED
