# Code review 2 - ui-lang-and-popover-clamp

Verdict: APPROVED

Round-1 findings (commit b0770c9, only tests/ui/test_0054_open_thread_follows_index_language.py changed):
1. FIXED: FRAME_SWITCHER_ENGLISH_BUTTON deleted.
2. FIXED: FRAME_SWITCHER_POLISH_BUTTON deleted; POLISH_BUTTON is used for both index and frame locators.
3. FIXED: FRAME_TIMEOUT_MS renamed to WAIT_TIMEOUT_MS (neutral); all uses updated.
4. FIXED (optional item): NEW_DOC_TITLE, NO_RELOAD_MARKER, FRAME_SWITCHER are named; "a" * 300 uses OVERLONG_TITLE_LENGTH.

Checks: no code comments added; no new magic constants; every constant is used (SETTINGS_TOGGLE, CATALOGS, FRAME_TEXT_KEY, NOTICE_KEY, FRAME included); names fit the file; no behavior change.

Tests: `scripts/ui_review_env.sh run tests/ui/test_0054_open_thread_follows_index_language.py` = 2 passed.
Mutation (copy in mktemp -d, deleted after; each mutant run twice):
- Storage listener disabled in _template/doc.html: test_open_thread_redraws_in_the_language_chosen_on_the_index_page fails 2 of 2; the notice test passes (expected: the notice is driven by index.html, not by the listener).
- `if (shownSlugNotice) showSlugNotice(shownSlugNotice);` removed from index.html: test_shown_slug_notice_follows_the_language_switch fails 2 of 2.
So each test kills its own mutant; both tests are needed.

No findings.
