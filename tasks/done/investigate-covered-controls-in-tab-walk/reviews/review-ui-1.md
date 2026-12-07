# UI review 1: investigate-covered-controls-in-tab-walk

Independent check of the false-positive claim: throwaway pytest (a `git archive` copy, using the repo `tests/ui/conftest.py` hub fixture), 25 sections with 6x-repeated long titles, long thread title, a long pinned shared note (both bars stuck), Tab and Shift+Tab, 200 stops each, at 375x800, 768x800, 1280x720. Check per focused control (not inside a bar, not `body`): its top is at or below the bottom of the visible bars, it is inside the viewport, and `elementFromPoint` at its centre hits the control. For `#toc-panel` entries (visible at 1280): inside the viewport and hittable.

Result: 0 violations in all 6 runs (41, 41, 66 distinct controls for Tab; 25 for Shift+Tab). The claim holds, also for long titles and the contents panel. Section tags (`+tag`) and Edit buttons were among the focused controls.

Mutation: with the rule removed, the shipped Shift+Tab cases fail (`Edit`, `+tag`, summaries covered) and the Tab cases pass. So the rule matters, and the investigation conclusion (no product defect while the rule exists) is credible.

Issue: the "before-without-scroll-padding" screenshots are identical to the "after" ones (same md5), so they prove nothing; see review-feature-1.md finding 1.

Verdict: CHANGES REQUESTED
