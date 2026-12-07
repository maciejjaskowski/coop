# UI review 1: escape-doc-title-in-page-head (HEAD 9c13922)

Verdict: APPROVED (with out-of-scope follow-ups below)

Method: throwaway hub on port 8174 (temp INTERACTIVE_DOCS_DATA), real Chrome via Playwright, 1440 and 375 widths.
Docs: `<img src=x onerror=...>`, `</title><script>...`, `"><svg onload=...>`, `Tom & Jerry "quoted" 'single'`, long title, Polish/CJK title.
Screenshots: `review-ui-screenshots-1/` (doc-<case>-<width>.png, index-<width>.png).

## Result (doc page)
- document.title, #thread-bar-title and h1 equal the literal title text exactly (once-escaped, not double-escaped) in all 6 cases x 2 widths.
- No `window.__p_*` flag set on any doc page: no script, onerror or onload ran. No injected img/svg elements.
- No console errors except the known 404. No dialogs.
- Thread bar truncates long title with ellipsis (see doc-long-375.png); h1 wraps.
- `tests/ui/test_0051_sanitized_markdown.py -m ui`: 10 passed.
- Empty title: API returns 400, so not reachable. Not tested.

## Findings (none block this task)
1. (Out of scope, security) Doc list `index.html` line 83 renders `${d.title}` unescaped. With the img-onerror title, `window.__p_img` was set on index at 1440 and 375, and a real `<img src=x>` and `<svg onload>` exist in the list. Same in `archive.html` line 36. Same class of bug as this task, different surface. File a follow-up task.
2. (Out of scope, layout) h1 does not break long unbroken strings. At 375, the long title gives scrollWidth 860 vs 375 (horizontal page scroll), and the `</title><script>...` title gives 387 vs 375. At 1440 no overflow. Pre-existing; the h1 needs `break-words`. Doc list also clips the long title and slug at the pane edge (index-1440.png).
3. (Out of scope, robustness) Creating a doc with a title whose slug exceeds the filename limit (~255 chars) gives HTTP 500 (OSError File name too long). Empty title gives 400.
