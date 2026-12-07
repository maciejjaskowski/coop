# UI review 2 - localize-shared-note-section-title (0e1156e)

Verdict: APPROVED

Method: in-process throwaway hub on a free port (stopped at script end), Chrome channel, Playwright. Two docs: default title and custom title "Moja notatka". Widths 1440, 1280, 768, 375; en and pl; 16 runs. The history search hit was made with the real header search box ("zebra") over the real /api/history, not an injected helper. Raw data: screenshots-ui2/measurements.json. Screenshots: screenshots-ui2/ (default-{en,pl}-{1440,1280,768,375}.png, custom-{en,pl}-{1280,375}.png).

Results
- Heading, contents entry (>=1280) or select option (<=768), thread bar, evidence link, resolve error, search hit: default doc shows "Shared note" in en and "Notatka wspólna" in pl at all widths. Custom doc shows "Moja notatka" as written in both languages in all six places.
- Horizontal overflow: 0 px in all 16 runs. Console and page errors: none.
- Contrast: thread bar indigo (67,56,202) 14 px, evidence link slate (30,41,59) 12 px, contents slate 14 px: readable. No colour change in this diff.
- Focus: evidence link shows the default browser focus ring.
- Resolve-error dismiss button: 24x24 at 1280/1440, 44x44 at <=768 (meets the rule).
- UI test file: 19 passed.

Findings (non-blocking, none caused by this change; the change only swaps text)
1. At <=768 px the evidence link is 24 px high and the contents select is 29 px high, below 44 px. Both had this size before the change. Suggest a follow-up task.
2. At 375 px the thread bar section label is clipped with an ellipsis (box 54-68 px wide). Same layout as before; English text is shorter than Polish, so no regression.
3. Template version v109 vs upgrade v110: not a finding (merge agent renumbers).
