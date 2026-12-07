# Feature review, round 1: i18n-language-switcher (commit 9b07682)

Compared with `tasks/review/i18n-language-switcher.md` and ADR 0054.

## Acceptance criteria
- Switcher in the sticky thread bar, `pl` and `en` only: MET (`#language-switcher`, one button per `MESSAGE_CATALOGS` key).
- Applies without reload: MET (marker test).
- Choice in `localStorage["interactive-doc-lang"]`, survives reload, wins over browser language: MET.
- `<html lang>`: MET.
- Storage failure still switches (in-memory `chosenLanguage`): MET.
- Comment times through `Intl`: MET for the formatter (`formatCommentTime(..., uiLanguage())`).
- ui-inventory entry: MET.

## Test run
`tests/ui/test_0054_language_switcher.py`: 12 passed (one run).

## Mutation checks (git-archive copy)
| Mutation | Result |
|---|---|
| do not write localStorage | 5 tests fail |
| do not call `renderLanguageSwitcher()` | 5 tests fail |
| drop `chosenLanguage` | 1 test fails (storage failure) |
| drop `aria-pressed` | 7 tests fail |
| drop `<html lang>` | 4 tests fail |
| drop `render(lastState)` in `setUiLanguage()` | **0 tests fail (survives)** |

## Findings
1. (medium) The page re-render on a switch is not tested. `test_switching_redraws_comment_times_in_the_chosen_language` calls `formatCommentTime` directly, so it passes without `render(lastState)`. A comment already on the page can keep its old time format after a switch and no test notices. Add a test with an existing comment older than a day (for example from 1 March) that checks the visible `<time>` text before and after the switch.

Verdict: CHANGES REQUESTED
