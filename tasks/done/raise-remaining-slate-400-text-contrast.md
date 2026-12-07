---
ui_principle: Contrast
adr: []
findings: []
severity: low
---

# Raise the contrast of the remaining slate-400 text

## Problem
Some text is still `slate-400` or `gray-400` and is below 4.5:1 on white: `+ new action`, the pencil `edit` control, "Click to add a comment", and the tag popover input placeholder (`gray-400`, about 2.5:1). The contrast helper in `tests/ui/test_0051_tag_button_contrast.py` does not blend alpha colours.

## Evidence
Reviews of `raise-tag-button-contrast` (batch 15), `tasks/done/raise-tag-button-contrast/reviews/`.

## Acceptance criteria
- [ ] Each text listed above reaches at least 4.5:1 at 375, 768 and 1440 px.
- [ ] The contrast helper blends alpha colours over the background.
- [ ] The template version and the changelog are bumped.

## Test plan
- The affected test file passes when run alone, 5 times in a row.

## Notes
- Non-blocking follow-up from the batch 15 reviews.

## Implementation
- `_template/doc.html` v100 (renumbered from v97 at merge) (changelog entry added): "+ new action", the "✎edit" control (hover slate-800) and the "Click to add a comment" hint (`.default-section-hint`) are `text-slate-600` instead of `text-slate-400`; the tag popover input has `placeholder:text-slate-500` instead of the default gray-400. Measured at 375, 768 and 1440 px, each is at least 4.5:1.
- `tests/ui/test_0051_tag_button_contrast.py`: the contrast helper now composites the ancestor background layers over white and blends the text alpha over the result; it reads the `::placeholder` colour for the input. New parametrised test over the five texts and three widths, plus a test that a 10 percent black text fails (proves alpha blending). All were red before the template change (12 failures) and green after.
- `agents/ui-inventory.md` documents the new colours.
- Screenshots: `tasks/review/raise-remaining-slate-400-text-contrast/screenshots/` (375, 768, 1440; tag popover open).
- Tests run: `tests/ui/test_0051_tag_button_contrast.py` alone 5 times, 16 passed each time; `tests/test_template_version_tagging.py` 4 passed.
- Known limitation: other `slate-400` text remains outside this task's list (for example the thread-bar separator, timestamps, empty-state captions, index page links).

## Review
- Round 1 (a3b0acc): feature, code and UI APPROVED in one round. Non-blocking: the contrast test checks the rest state only (hover and focus not covered); remaining slate-400 text outside this task (thread bar timestamps, empty states, index links).
- Merged at template v100 (renumbered from v97). Reports in `tasks/done/raise-remaining-slate-400-text-contrast/reviews/`.
