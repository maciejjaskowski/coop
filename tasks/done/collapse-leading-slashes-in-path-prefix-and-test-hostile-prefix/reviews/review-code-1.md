# Code review 1: collapse-leading-slashes-in-path-prefix-and-test-hostile-prefix

Commit 5396604. Verdict: APPROVED

## REVIEW_CODE checks
- Comments: none in the new JS or the new test file. The only prose is the template history block (v108 entry), which is allowed.
- Magic constants: the regex is named `LEADING_SLASHES`; the test file names every literal (`MARKUP_PREFIX`, `FOREIGN_HOST`, `FOREIGN_PREFIX`, `DOUBLE_SLASH_PREFIX`, `INJECTED_IMAGE_SELECTOR`, `SETTLED_FRAMES_JS`). No config value needed.
- Docs: `agents/ui-inventory.md` updated (v108 sentence). `agents/architecture.md` line 60 says the pages derive `PATH_PREFIX` from `location.pathname`; still true, no change needed. `coop-api.md` is not in this repo.
- Template version: header is 108; `upgrade` max is 107; history entry v108 present. `tests/test_template_version_tagging.py`: 4 passed.
- Test file name: no ADR (`adr: none`), so no number to match.
- Backend 501 passed; UI hostile file 6 passed; favicon file 13 passed.

## Findings
1. (nit) The markup-prefix test passes with and without the fix (confirmed: all 3 markup tests pass in each single-page mutant). Judgement: acceptable as a regression guard, because the acceptance criterion names exactly those assertions and the browser percent-encodes `"><img ...>` in `location.pathname`, so no input can make it fail before the fix. To make it stronger, assert the encoded `PATH_PREFIX` value too, and drop `assert FOREIGN_HOST not in requested_hosts` from it (it is vacuous there: no foreign host exists in that test). Not blocking.
2. (nit) `LEADING_SLASHES` and the `PATH_PREFIX` line are copied in three pages. This follows the existing pattern (`PAGE_FILE_SUFFIX`, `FAVICON_ROUTE` are also copied); the pages cannot share the head script before `document.write` loads shared files. No action.
3. (nit) `CollapsingProxy` has a bare `inner` attribute; naming is fine, and it is test-only.

## Mutation check
Done on `git archive` copies under `/tmp/mut-*` (macOS `sed -i ''`, confirmed with grep that the collapse is gone). Removing it on `index.html`, `archive.html` or `_template/doc.html` separately makes exactly one test fail each (the `//` test for that page). The real worktree was not changed.
