---
ui_principle: Consistency
adr: []
findings: []
severity: low
---

# Record the manual browser tab favicon check

## Problem
The tab icon must show in Safari, Firefox and Chrome. Headless tests cannot show a tab icon, so the check is manual. `declare-favicon-link-in-pages` added the link tag, but nobody recorded the manual result.

## Acceptance criteria
- [ ] A person checks the tab icon of the landing, doc and archive pages in Safari, Firefox and Chrome.
- [ ] The result (browser, version, pass or fail) is written in this task file.

## Test plan
- Manual: open each page in each browser and look at the tab.

## Review
Result: the owner checked the favicon manually in browsers on 2026-12-06 and reported "tak, działa" (works). Browser names and versions were not recorded.
