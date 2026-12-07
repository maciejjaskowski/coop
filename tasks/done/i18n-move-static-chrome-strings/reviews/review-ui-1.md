# UI review 1: i18n-move-static-chrome-strings (commit 45be5cf, ADR 0054)

Method: real Chrome (Playwright, channel chrome), throwaway hub on a free port with a temp data dir (not 8123/8161), doc page in en and pl at 375, 768, 1440. Scripts audit raw keys, `undefined`, overflow, clipping, touch targets, contrast, focus, runtime switch (no reload marker, drafts), offline banner, tasks widget. Screenshots: `screenshots-ui/` (`en|pl-<w>-top.png`, `-full.png`, `switch-*`, `offline-*`, `forms-*`, `focus-pl-1440.png`, `tasks-pl-*`).
Template v84 on branch vs v83 on upgrade: non-blocking, as agreed.

## Passed
- Toolbar, buttons, tooltips/titles, placeholders, aria-labels, contents toggle/heading, sensitive badge, metrics heading/empty, tasks heading/empty, new-section and new-note forms, language switcher: translated in en and pl at all 3 widths. No raw catalog keys and no `undefined` in text, title, aria-label or placeholder (all 6 combinations, plus after switching).
- Runtime switch en -> pl -> en at 375/768/1440: no reload (window marker kept), no console errors, drafts kept (open new-section title and a comment draft survive both switches). 28 of 29 `data-i18n-*` elements change on switch (the 1 unchanged is the literal "Markdown…" placeholder, same in both).
- Polish length: no horizontal overflow (scrollWidth == innerWidth at 375/768/1440), no clipped or off-screen controls; toolbar wraps cleanly at 375 (see `pl-375-top.png`, `forms-pl-375.png`), single row at 1440. Long Polish task name wraps in the tasks widget.
- Touch targets at 375: all toolbar buttons (Kolumna z lewej/prawej, Zwiń/Rozwiń wszystko, Ukryj nieaktualne) and Wyślij are >= 44 px high in en and pl. At exactly 768 they are 26 px high (`max-md` does not apply); owner-pending, non-blocking.
- Focus: 14 Tab stops per viewport in pl, every one shows an outline or ring (`focus-pl-1440.png`).
- Offline banner: white on red-700, passes contrast; wraps without overflow in pl at 375 (`offline-pl-375.png`).

## Blocking findings
1. Offline banner is not translated. In pl (and after switching), the banner reads "Cannot reach the hub. 1 message is not sent yet; saved in this browser, retrying automatically." and "Sending failed." Cause: `updateOfflineBanner()` (`_template/doc.html` ~4525-4529) and the constants `UNSENT_NOTE_SAVED` / `UNSENT_NOTE_MEMORY_ONLY` (~4304-4305) are English literals; no catalog keys exist. The implementation note says the banner is re-applied on switch, but it only re-runs the English text. Evidence: `offline-pl-375.png`, `offline-pl-768.png`, `offline-pl-1440.png`. Fix: add en and pl keys (with plural forms), use `t()`, and call `updateOfflineBanner()` from `setUiLanguage`.
2. Tasks widget is half translated. In pl the summary "1 new · 0 in progress · 0 review · 1 done" and the per-task status labels "New" / "Done" stay English; only the heading ("Zadania"), empty state and "✓ gotowe" are Polish. Evidence: `tasks-pl-1440.png`, `forms-pl-*.png` (widget text captured in the audit: `Zadania / 1 new · 0 in progress · 0 review · 1 done / Done / New`). Fix: catalog keys for the summary and the status labels, re-rendered on switch.
3. Not every tooltip updates on runtime switch. After pl -> en, elements with title "Dołącz obraz" (the attach-image label in compose areas) remain next to the new "Attach image" ones (2 stale, 2 fresh at 1440 on a fresh doc). Fix: re-render these labels (or give them `data-i18n-title`) in `setUiLanguage`.
4. Status line "live — v1" (`#status`, `_template/doc.html` ~4358) is an English literal in pl. It is visible chrome next to the title at every width. Fix: catalog key with `{version}` parameter.

## Non-blocking notes
- "Notatka wspólna" (shared-note section heading, TOC entry, select option) shows in Polish when UI is en. It comes from the backend constant `SHARED_NOTE_SECTION_TITLE` (`src/interactive_docs/storage.py:740`), a section id/title, not template chrome. Belongs to `i18n-move-dynamic-strings` or a follow-up decision. The inner toggle `shared_note.toggle` is translated.
- Seed content ("Start writing — ...", "Files, reports, ..."), action chips (Looks good / Needs changes / Done), column name "Main", section titles are document data, not chrome. The metrics sparkline tooltip lag is already declared by the task.
- Touch targets below 44 px at 375 (pre-existing, not caused by this change): `#toc-select` 137x29, `#thread-search-input` 320x30, `+ Add a new section` / `+ Dodaj nową sekcję` 111x16, `+ Dodaj notatkę` 86x16, auto-open checkbox 16x16, column collapse/width/remove 14-19 px, action chips 24 px high, `+tag` 28x16, `✎edytuj` 39x16 (en 28x16), `Edytuj` 35x16, `+ nowa akcja` 73x16. Polish labels are wider, so they do not make any target smaller. Search-box target was fixed on upgrade (`raise-search-box-touch-target`); this branch predates that merge, so the 30 px reading is expected here.
- Contrast below 4.5:1 (pre-existing slate-400/300 and indigo-300): `live — v1`, breadcrumb separator, `+tag`, `✎edit`, `+ new action`, column title "Main" and collapse/width buttons (2.45-2.56), `×` and drag handle (1.4-1.8), metrics and tasks heading/empty text at 1440 (2.56). Same values in en and pl.
- At 768 and 1440 the TOC shows a `Hide contents` button 109x22 and language buttons 53-59x24; fine for desktop (>= 24), listed for completeness.

## Verdict
CHANGES REQUESTED

1. Translate the offline banner (both messages and the two unsent notes) with catalog keys and re-apply it in `setUiLanguage`.
2. Translate the tasks widget summary line and the New/In progress/Review/Done status labels, and re-render on switch.
3. Make attach-image labels (and any other JS-rendered tooltips) update on runtime language switch.
4. Translate the `#status` "live — v{version}" line.
5. Add UI tests for items 1-4 (pl banner text, pl task summary, title after switch, status).
