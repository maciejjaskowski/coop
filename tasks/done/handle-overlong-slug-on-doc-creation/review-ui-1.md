# UI review 1: handle-overlong-slug-on-doc-creation (HEAD f4d9e35)

Verdict: APPROVED (one low-priority finding, no blocker).

Setup: throwaway hub on port 8294, temp data dir, stopped by PID. Hub 8161 not touched. Playwright, Chrome, viewports 1440x900 and 375x812.
Docs created via POST /api/docs (the "New thread" form in the doc list calls the same endpoint): a 330-char title, and a second 321-char title with the same first 200 chars.

## Results
- Slug is 100 chars: `quarterly-platform-migration-readiness-assessment-covering-quarterly-platform-migration-readiness-as`. The second doc gets `...-as-2`, so the two are distinct and stable. PASS.
- Titles are NOT truncated: tab title is the full 330 / 321 chars; the doc page head shows the full title; the thread bar shows an ellipsised title (existing behaviour). PASS.
- Doc list row: full title wraps; slug under it wraps over 4 lines in the sidebar, no overflow. Two rows are distinguishable by title text and by the `-2` slug suffix. PASS.
- Doc page at 1440 and 375: documentElement scrollWidth equals innerWidth, no element beyond viewport. No horizontal scroll. PASS.
- URL: `/<100-char-slug>/` loads, doc.html loads. PASS.

## Findings (ranked)
1. LOW, No surprises principle: the user is never told the slug was shortened. The UI shows the title in full and the (shortened) slug in the list row with no notice, and the create response only returns the slug. The result is usable, so this is not a blocker. Optional: show a hint when slug is shorter than slugify(title), or accept it as is.
2. INFO, not caused by this change: at 375 the doc list page has horizontal overflow (scrollWidth 442 vs 375). Cause: sidebar `w-96` (384px) plus rail. It happens with any title; it is not slug related.
3. INFO: two long titles that differ only after char ~100 can look the same in the list sidebar when wrapped; the `-2` suffix and the full title are the only cues. Acceptable.

## Evidence
tasks/review/handle-overlong-slug-on-doc-creation/screenshots/: review-ui-list-1440.png, review-ui-list-375.png, review-ui-doc1-1440.png, review-ui-doc1-375.png, review-ui-doc2-1440.png, review-ui-doc2-375.png
