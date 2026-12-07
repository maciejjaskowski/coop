# UI review 1: change-markers-and-reply-evidence (HEAD 9a192ea)

Verdict: CHANGES REQUESTED (no blockers; 4 minor fixes, 1 note)

Method: real Chrome via Playwright, throwaway hub on port 8171, widths 1440/1280/768/375. Screenshots in `review-ui-screenshots-1/`.
UI test file `tests/ui/test_0055_change_markers_and_reply_evidence.py`, run once with `-m ui` (pytest.ini excludes ui by default): 22 passed.

## Checked and fine
- "updated just now" pill in the title bar at all 4 widths; no horizontal overflow at any width, with and without the diff open.
- Marker hit area 120x24 px; contrast 6.4:1 (#92400e on #fef3c7); focus ring 2px amber; Enter opens the diff and moves focus to "Close changes".
- Word diff: ins green (about 7:1), del red with line-through; legend shown; hostile HTML inert (covered by test).
- Evidence: section-id link opens a collapsed section in-app and scrolls it below the sticky bar (top 85px, bar 56px; URL unchanged). `javascript:` and `file:` URLs and unknown section ids render as inert text, no anchors. Evidence links 24 px high. Long URL wraps at 768 and 375.
- New marker on another section while a draft is typed: draft text and focus kept. Marker survives reload. Collapse all / Expand all / Fold unaffected. Sticky bar does not hide the marker or the diff.
- An identical rewrite stores no history, so no marker appears (no "matching-contents chip" exists in this change; nothing to check).
- Console: only the Tailwind CDN warning and one 404 that is not from this change.

## Findings
1. Contents (ToC) marker missing below xl (minor). At 768 and 375 the `#toc` panel is hidden and the replacement `#toc-select` dropdown shows no "updated" hint. The title-bar marker still works, but the "in the contents list" promise of ADR 0055 does not hold on narrow screens. Fix: add " (updated)" to the option text of changed sections.
2. Word diff glues paragraphs together (minor). With two paragraphs changed the diff reads "alpha ~~beta gamma deltakeep~~ + BETA2 gammakeep this paragraph..." (`diff-375.png`, `diff-1280.png`): no space or break at the paragraph boundary, so removed and added words fuse. Fix: emit a space or line break between block elements when flattening HTML for the diff.
3. Diff controls clipped at 375 (minor). "Close changes" is cut at the right edge ("Close chan", `diff-375.png`). Send and evidence text are clipped the same way: the section column is wider than the visible area although the document does not scroll. The shell clipping is older than this change, but the new Close button sits in the clipped area. Fix: let the diff header wrap (`flex-wrap`) and check the column width at 375.
4. Inert evidence text contrast below AA (minor). `--evidence-inert-fg` #64748b on the reply background (about #eef2ff) is 4.26:1, under 4.5:1. Use #475569 (6.8:1, same as the quote colour).
5. ToC marker font is 10px (note). `.toc-change-marker` is 0.625rem; contrast is fine but the text is small. Consider 0.6875rem or 0.75rem.
