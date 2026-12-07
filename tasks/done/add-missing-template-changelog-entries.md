---
ui_principle: Documentation
adr: []
findings: []
severity: low
priority: P2
---

# Add the missing header changelog entries v47 to v54 in doc.html

## Problem
The version history comment at the top of `_template/doc.html` has no entries for template versions 47 to 54. `test_template_version_tagging` only checks the current version, so the gap is silent. During the merge of wave 2 an entry (v55) was already lost once.

## Evidence
- Seen in the code review of `sticky-thread-header-and-toc-scroll-spy` (round 1, item 1) and in the wave 2 merges.

## Acceptance criteria
- [ ] Every version from 47 to 54 has a one-line entry in the header changelog, in descending order.
- [ ] Entries come from `git log` of `_template/doc.html` and from the task files in `tasks/done/`.
- [ ] Entries are in one order (newest first) and none is missing for versions 55 to 57.

## Test plan
- Existing `test_template_version_tagging` stays green.
- Consider extending it to assert that every version from the first entry to the current has an entry (cheap).

## Notes
- Do not rewrite old entries; add only the missing ones.

## Implementation
- `_template/doc.html` (history comment only, no behaviour change, no version bump): added entries v47 to v53 after v46, plus a v54 (ADR 0051, sanitize rendered markdown) entry. Entries come from the `upgrade` first-parent merge commits of each version.
- Order: the existing block is ascending (v12 first, v117 last), not descending as the task says. New entries follow the file's order; no old entry was moved or rewritten.
- `tests/test_template_version_tagging.py`: new test `test_header_changelog_has_an_entry_for_every_version_up_to_the_current_one`, range 42 to the current version (`FIRST_VERSION_WITH_A_COMPLETE_CHANGELOG`).
- Tests run: `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui` passed. Mutation in a `git archive` copy (entries v50 to v52 removed): the new test failed with `[50, 51, 52]`.
- Open questions: (1) v40 and v41 have no entry either (the test starts at 42 for that reason); a follow-up could add them. (2) The existing v54 entry describes the `#thread-bar`, which merged as v57; it was left unchanged, so v54 now has two entries. (3) The v47 text avoids the words "subthread" and "sub-thread", because `test_template_has_no_subthread_or_nested_item_ui` forbids them in the template.

## Review
Round 1: feature APPROVED, code APPROVED (low non-blocking findings, filed as follow-ups), UI N/A (tests, docs and a template header comment only). Reports in `tasks/done/test-and-doc-tidy/reviews/`.
Merge: `upgrade` merged into the branch (batch `test-and-doc-tidy`, six tasks); no template body change, so no version renumber. CSV regenerated.
Follow-ups: changelog entries for v40 and v41; stricter header-line match in the changelog test.
