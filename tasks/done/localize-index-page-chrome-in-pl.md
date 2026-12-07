---
ui_principle: Consistency
adr: [adr/0054-full-i18n-message-catalog.md]
findings: []
severity: low
---

# Localize the index page chrome in pl

## Problem
On the index page the strings "Sensitive information" (badge), "Archive" and "New thread" stay in English when the language is `pl`.

## Evidence
UI review of the batch 19 tasks (`tasks/done/` review reports of the i18n tasks).

## Acceptance criteria
- [ ] The three strings come from a message catalog (en and pl) on the index page.
- [ ] A language switch changes them.
- [ ] `index.html` and `archive.html` keep working without a hub-side change.

## Test plan
- UI test in pl and en: the three strings match the catalog.

## Notes
- Non-blocking follow-up from the batch 20 merge reviews.

## Implementation
- Finding: the three strings were already catalog-driven in `index.html` (`index.sensitive_badge`, `index.archive`, `index.new_thread_submit`, en + pl in `_template/messages/`), delivered by `i18n-server-rendered-strings` (ADR 0054). No product code change and no template version bump were needed. The gap was test coverage: existing tests never asserted the badge or the Archive button text.
- Added `tests/ui/test_0054_index_page_chrome.py` (3 tests): per language, badge, Archive button and New thread button text equal the catalog value; and the three strings differ between en and pl. `archive.html` is untouched and still covered by `test_0054_server_rendered_pages.py`.
- Tests run: new file 3 passed. Mutation check on a `git archive` copy (pl Archive value set to English, New thread button bound to the Archive key, badge bound to the title key): 3 failed.
- Screenshots: `tasks/review/localize-index-page-chrome-in-pl/screenshots/index-{en,pl}-{1440,375}.png`.
- Limitations: the index page has no in-page language switcher; "a language switch" is tested by changing the stored language and reloading.

## Review
- Round 1: feature APPROVED, code APPROVED, UI N/A (test-only, no markup or product change).
- Mutation proof: 4 mutants killed by the new tests.
- The task needed only tests: the strings were already localized by earlier work (i18n-server-rendered-strings, ADR 0054).
- Reports: `tasks/done/localize-index-page-chrome-in-pl/reviews/`.
