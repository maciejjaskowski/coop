# Feature review 1 - raise-remaining-slate-400-text-contrast (a3b0acc)

Verdict: APPROVED

Acceptance criteria
- Each listed text >= 4.5:1 at 375/768/1440: MET. Independent measurement in real Chrome (own alpha-aware script, own luminance math), en and pl:
  - +tag rest slate-600 7.58, hover indigo-600 6.29
  - + new action / + nowa akcja rest 7.58, hover 6.29
  - edit / edytuj rest 7.58, hover slate-800 14.63
  - default section hint ("Click to add a comment") slate-600 7.58
  - tag popover placeholder slate-500 4.76 (lowest value; passes)
  Identical at all three widths and both languages.
- Helper blends alpha: MET (see code review; math verified, and a 10 percent black text test fails as expected).
- Template version and changelog bumped: MET (v97, changelog entry in header comment).
- Test plan: test file passes (16 passed, run once by me; implementer reports 5 runs). tests/test_template_version_tagging.py: 4 passed.
- Mutation on a git archive copy (4 classes reverted to slate-400 / default placeholder): 12 of 16 tests fail; the 4 unaffected (+tag) pass. The tests catch the regression.
- Stray symlink: /Users/maciej.jaskowski/Projects/coop-worktrees/upgrade/.venv/.venv does not exist. Report is not reproducible.

Non-blocking
- v97 here vs upgrade's v97: merge agent renumbers.
- Other slate-400 text remains (thread-bar separator, timestamps, empty-state captions, index links); the implementer documented this as out of scope.
