# UI review 1 - localize-shared-note-section-title (48c3f59)

Verdict: CHANGES REQUESTED (feature findings only; no layout defect)

1. History search result meta shows the stored Polish title in English (review-feature-1.md finding 1). Principle: Consistency.
2. Custom title replaced in English (review-feature-1.md finding 2).

Passed
- en and pl at 1440, 1280, 768, 375: no horizontal overflow, no console errors, no page errors. Screenshots: screenshots-ui1/{en,pl}-{1440,1280,768,375}.png.
- Language switch en -> pl at 1280 without reload: title changes to "Notatka wspólna", no errors.
- Existing UI test file: 5 passed.
