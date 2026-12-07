# UI review 1: keep-drafts-across-thread-switch-in-sensitive-mode (commit 779ff0e)

Verdict: **APPROVED** (no blocking finding caused by this change; pre-existing issues listed as non-blocking).

Method: throwaway hub (port 7391, sensitive mode ON, two seeded docs `first-thread-alpha`, `second-thread-beta`), real Chrome via Playwright, widths 375 / 768 / 1440, locales en and pl. Draft typed, thread switched through the landing list (`.thread-link`; at 375 the list is opened with `#toggle-left-pane`), switched back, then a full reload. Screenshots in `screenshots/`.

## Results
| Check | 375 | 768 | 1440 |
|---|---|---|---|
| Draft back after switch and back (en, pl) | pass | pass | pass |
| Other thread box empty (no leak) | pass | pass | pass |
| Draft text in any localStorage/sessionStorage (top + frame) | none | none | none |
| Full reload loses draft | pass | pass | pass |
| Horizontal overflow (page and iframe) | none | none | none |
| Badge and note text clipped (en, pl) | no | no | no |
| Textarea focus ring (`:focus-visible`, 1px auto outline rgb(0,95,204)) | pass | pass | pass |

Storage keys present are only the old unrelated ones (`interactive-doc-change-viewed:*`, `interactive-doc-collapse:*`, `scrollPos:*`); no draft/outbox key.

Tooltip (title attribute) read from the DOM, both correct and without the old thread-switch clause:
- en: "...They are not saved, and they are lost if you reload or close the tab."
- pl: "...Nie są zapisywane i giną po przeładowaniu lub zamknięciu karty."
Native tooltips cannot be screenshotted; text length is the browser's concern, not clipped by our CSS. Visible badge ("Sensitive information" 137 px, "Informacje poufne" 121 px) and note ("Sensitive mode: unsent text is not saved." 231 px, pl 284 px) fit on one line at all widths (see `375-pl-3-back-draft-restored.png`, `1440-pl-3-back-draft-restored.png`).

Screenshots: `{375,768,1440}-{en,pl}-1-draft-typed.png`, `-2-second-thread.png`, `-3-back-draft-restored.png`, `-4-focus.png`, `-5-after-reload.png`, `375-en-6-list-expanded.png`.

## Findings (all non-blocking, none introduced by this commit)
1. Contrast: Sensitive badge text rgb(217,119,6) on rgb(255,251,235), 12 px, ratio **3.07:1** (< 4.5). The note text (180,83,9) is 4.80:1 and passes. Pre-existing colour; fix by using amber-700 or darker for the badge text (index.html badge and doc.html badge).
2. Touch targets below 768 (375): many controls under 44 px, for example in the list: Archive 42x16, "+ Add thread" 73x16, "Archived threads" 282x16, "x" 8x12; in the doc: "+ Add a new section" 110x16, "+ Add a note" 69x16, "+tag"/"edit" 28x16, auto-open checkbox 16x16, toc select 120x29. Send button and the list toggle (44 wide) pass. Pre-existing, not related to drafts.
3. At exactly 768 the layout is the desktop split pane and the same small targets (below 24 px at desktop: Archive 42x16, edit 28x16, "x" 8x12, section "x" 16x16) apply. Owner-deferred known issue: noted, not blocking.
4. The tooltip is a `title` attribute: not reachable by touch. The visible note covers the main message, but the "kept while you switch threads" nuance is not visible on phones. Optional improvement.
5. Index page chrome stays English in pl ("Sensitive information" badge, "Archive", "New thread"). Pre-existing, outside this task.
6. At 375 the comment textarea is two lines high; a longer draft is partly hidden until focused or scrolled (`375-pl-3-back-draft-restored.png`). Pre-existing sizing.

Not edited: code, commits. Hub stopped.
