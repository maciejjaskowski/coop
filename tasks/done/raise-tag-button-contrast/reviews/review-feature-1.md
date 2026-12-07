# Feature review 1: raise-tag-button-contrast (9ac4032)

Checks
- Criterion 1 (+tag text >= 4.5:1): met. text-slate-600 on white = about 7.6:1. test_0051_tag_button_contrast.py passes at 375/768/1440.
- Criterion 2 (other tag controls consistent): met. Hover stays indigo-600 (about 6.3:1), touch-target classes untouched.
- Mutation check on a git archive copy (slate-600 -> slate-400): the test fails 3/3 (ratio 2.56 < 4.5). Real worktree not touched.
- Screenshots (375 checked): +tag is readable beside the "General" heading.
- Tests: test_0051_tag_button_contrast 3 passed; test_0051_tag_button_touch_target 4 passed; test_0051_tag_editor_dismiss 7 passed; backend 370 passed.

Notes (outside the criteria, not blocking)
- Cancel in the tag popover: text-slate-500 on white = about 4.76:1, passes AA.
- Tag chips: slate-700/slate-200, emerald-800/100, indigo-800/100, amber-800/100 all above 4.5:1 by estimate.
- Popover text and Save (white on indigo-600, about 6.3:1) pass.
- Still below 4.5:1 and near the tag controls: "+ new action" (text-slate-400, line 1202), the edit links (text-slate-400, text-[10px]), the "Click to add a comment" hint, and the input placeholder. These are outside this task; suggest a follow-up task for slate-400 text across the template.
- Hover/focus: hover colour readable. No focus style was changed; no regression.

1. None blocking.

APPROVED
