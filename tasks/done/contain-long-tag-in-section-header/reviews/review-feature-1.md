# Feature review 1: contain-long-tag-in-section-header (commit 2a36c1a)

## Checked
- Backend: `.venv/bin/python -m pytest -q -p no:tach`: 349 passed, 1 skipped.
- UI: new test file plus `test_0051_hostile_tags.py`: 6 passed.
- Throwaway browser matrix (375/768/1440): 1 long tag (200 x "a"), tag with 40 words and spaces, 1 long + 4 short tags, 200 Hebrew-letter tag, hostile `<img onerror>` x8, 2 short tags. In every case the chip stays inside the card (edges within 1 px), no chip scrollWidth overflow, the page has no horizontal overflow, and the full text is present (spaces case differs only by a trailing space the browser trims).
- A long chip wraps to 3-4 lines at 375 px (84 px high), is fully visible, and `rounded-2xl` gives a sane shape. Short tags next to a long one stay in their own colours, unchanged.
- Tag editor popover opens and works with a long tag (input holds the full value, Save/Cancel visible).
- Contents panel (ToC) chip is NOT changed: it keeps `whitespace-nowrap` and is still clipped at 1440 px (before and after screenshots are the same there). The task scope says "section header", so this is not a blocker; see finding 2.

## Mutation check (git-archive copy, doc.html class string changed)
| Mutant | Result |
|---|---|
| full revert (`rounded-full ... whitespace-nowrap`) | 2 failed (both `is_fully_visible` tests), 2 passed |
| drop `max-w-full` and `break-all` | 2 failed, 2 passed |
| drop `break-all` only | 2 failed, 2 passed |
| drop `max-w-full` only | 4 passed (redundant for this input, acceptable) |

The fix is covered: reverting it fails the new tests.

## Findings
1. (should fix, low) `test_long_tag_does_not_widen_the_section_card` is vacuous. It passes under the full revert, because the card clips the overflowing chip and keeps its width even before the fix. It cannot detect the regression it is named after. Either assert something that does change (for example article `scrollWidth - clientWidth <= 1`) and prove it fails on the mutant, or delete it (test 1 already covers the acceptance line).
2. (note, follow-up task) The ToC chip in `tocEntryMetaHtml` still clips a long tag (`whitespace-nowrap`, 9px chip). Same root cause, other place; file a follow-up in `tasks/todo/`.
3. (note, pre-existing) At 375 px the tag editor popover (w-56, `left-0` of the `+tag` button) overflows the right viewport edge when `+tag` sits right of short chips (x=254 + 224 > 375). Same on baseline with two short tags.
4. (note) `break-all` splits normal multi-word tags mid-word only when wider than the card; implementer states this. Accepted.

Acceptance criteria 1 and 2 are met. The test plan is met except finding 1.

Verdict: CHANGES REQUESTED
