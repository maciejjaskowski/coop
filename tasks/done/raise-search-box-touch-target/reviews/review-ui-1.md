# UI review 1: raise-search-box-touch-target (commit eaaadec)

Verdict: APPROVED (one non-blocking open point, below).

Method: throwaway hubs (temp data dirs, ports 7311-7313, stopped by PID), real Chrome via Playwright, seeded doc with a 120-character title.
- after = this worktree (template v82).
- before = `git archive upgrade` (template v83, has the language switcher).
- merged = the before copy plus this task's one-line class change. Reason: this branch is based on an older `upgrade` that has no language switcher, so before/after are not like for like. The merged copy shows what the header will look like after merge.

## Measurements of `#thread-search-input` (height px; document/header overflow = none in every row)

| width | before (upgrade) | after (branch) | merged |
|---|---|---|---|
| 375 | 30 | 44 | 44 |
| 600 | 30 | 44 | 44 |
| 767 | 30 | 44 | 44 |
| 768 | 30 | 30 | 30 |
| 1280 | 30 | 30 | 30 |
| 1440 | 30 | 30 | 30 |

- Overflow: scrollWidth equals clientWidth for document and header at every width and in all three variants.
- 375 px: input x 39..359 of 375, so it fits. It sits on its own row under the language switcher (44 px high). The language switcher, toc-select and title stay on screen. Nothing is pushed off. Font size stays 14 px, the placeholder is fully readable.
- 600 and 767 px: input 44 px on its own row, right aligned, inside the viewport.
- Desktop (1280, 1440): size and position are the same as before (merged vs before identical, 30 px >= 24 px).
- Typing and focus: at 375 px focusing and typing "telemetry" works, value is kept, the browser focus ring is shown (outline auto, 1px), no overflow while typing.
- Contrast: colours not changed by the diff (placeholder/text/border classes unchanged).
- Performance: CSS-only change, no script or layout work added.

## Non-blocking point (owner decision, NOT approved here)
At exactly 768 px the box stays at desktop height (30 px here; the task notes name 24-26 px). Tailwind `max-md` is max-width 767 px, but REVIEW_UI.md says touch widths are <= 768 px. This is the known open owner decision (options A/B/C in the decisions doc). This review does not approve that point either way. It does not block this task, because the task keeps the same behaviour as the Send button task.

## Screenshots (screenshots/)
- review-ui-before-375.png, -768.png, -1440.png
- review-ui-after-375.png, -768.png, -1440.png
- review-ui-merged-375.png, -768.png, -1440.png
- review-ui-after-375-typing.png (typing, focus)
