# Feature review 2: make-old-marked-del-fallback-keep-single-tilde (commit 8445929)

Verdict: APPROVED

Rework only removes dead code and a stale comment; behavior is unchanged. Fenced code blocks still render as `<pre><code>` with literal `~~fenced~~` (test_tildes_inside_code_stay_code passes). Single and double tildes stay literal (12/12 UI tests). Sanitized markdown UI tests 10/10. No regressions found.
Not done: no manual browser screenshot; real-browser Playwright runs stand in for it.
