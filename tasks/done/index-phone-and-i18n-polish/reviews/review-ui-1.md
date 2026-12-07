# UI review 1: index-phone-and-i18n-polish

Verdict: APPROVED, with open items (see "Not verified"). Reviewer: UI reviewer, round 1. Method: Playwright (chromium) against a throwaway hub on a free port, widths 1440/1280/768/375, en and pl. Screenshots: `screenshots-ui1/`.

## Findings

1. (low, nit) The gear is at the start of the links row, not at the right edge: at 1440 it sits left of "New agent? Get protocol" (`index-gear-open-en-1440.png`). The row was already on its own line before the change (`baseline-header-1440.png`), so the header layout is otherwise unchanged. At <=768 px the row grows by about 12 px because of the 44 px gear. No action needed.
2. (low) A thread open in the right-hand iframe keeps its old language after a switch on the index page until it reloads. The implementer lists this as an open question. The index page relabels at once; the doc page does not. Suggest a `storage` event listener in `doc.html` as a follow-up task.
3. (low, nit) Entering the phone layout with no thread open and a stored collapsed list opens the list (`nothread_collapsed_then_375: list visible`). On a phone this is the sensible state (nothing else to show) and the implementer states it as a limit. No action needed.
4. (low, nit) The doc page keeps its own language control (3 matching elements in the doc page DOM). This is the earlier doc-page switcher, not new. It writes the same key, so the setting stays global. Not a violation of the decision (which names the index, archive and 404 pages).
5. (low, nit) The gear is the text glyph U+2699; on macOS Chrome it renders as an emoji-style dark gear (`index-gear-open-pl-375.png`). It is clear enough; contrast measured 7.24:1.

No blocking findings.

## Measurements (identical in en and pl)

| Check | 1440 | 1280 | 768 | 375 |
|---|---|---|---|---|
| Gear size (px) | 32x32 | 32x32 | 44x44 | 44x44 |
| Language buttons (px) | 32 high | 32 high | 44 high | 44 high |
| Gear contrast | 7.24 | 7.24 | 7.24 | 7.24 |
| Language button contrast | 6.29 / 10.35 | same | same | same |
| Horizontal overflow, closed / open | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Panel right edge vs viewport | 359 / 1440 | 359 / 1280 | 359 / 768 | 306 / 375 |

- Focus ring: solid 2 px indigo (rgb 79,70,229) on keyboard focus; the gear is the first Tab stop.
- Keyboard: Enter opens (`aria-expanded=true`), Escape closes and focus returns to `#settings-toggle`, Space opens again. All four widths, both languages.
- Switching: the h1 changes at once (`Interactive docs` to `Interaktywne dokumenty` and back), `aria-pressed` and `html lang` follow, `interactive-doc-lang` is written, the choice persists across reload, the panel starts closed after reload.
- Archive and 404 pages: 0 settings elements at every width; headings follow the stored language ("Zarchiwizowane wątki"/"Archived threads", "Nie znaleziono wątku"/"Thread not found"); no overflow.
- The gear shows only on the index page.

## Task 3: resize across the phone breakpoint (1440 start, thread open)

- 1440 open, 375 collapsed, 700 and 767 collapsed, 768 open, 769, 1000, 1440 open.
- Stored desktop collapse: 375 collapsed, back to 1440 collapsed (stored choice honoured). Reopen works.
- Round trip 1440 to 375 to 1440: 2 class mutations on `#left-pane` (one per crossing), no flicker or stuck state.
- No thread open: 375 list visible, back list visible.
- Screenshots: `resize-1440-thread.png`, `resize-375-thread.png`, `resize-1440-back.png`, `resize-nothread-375.png`, `resize-nothread-stored-collapsed-375.png`.

## Tasks 1 and 2: actual strings (doc page, 1280)

- en banner: "Claude proposed an update to this note just now -- edit below, then Save ..."; saved label "Last saved just now". No "0h00" in the page body.
- pl banner: "Claude zaproponował zmianę tej notatki przed chwilą -- ..."; saved label "Ostatnio zapisano przed chwilą". No "0h00".
- History heading from the real `historyDiffHtml`: en "Changes from Version 1 to Current" (unchanged); pl "Zmiany od wersji 1 do bieżącej".
- Screenshots: `doc-shared-note-en.png`, `doc-shared-note-pl.png`. The "7m ago" / "7 min temu" forms are covered by `test_0054_shared_note_relative_age.py` (fixed clock); I saw only "just now" in the real UI.

## Not verified (blocked)

The disk of the review machine became full (ENOSPC) while I ran the four test files. I could not complete the sequential runs. Results I got before it:
- `test_0054_server_rendered_pages.py`: 7 passed, 1 skipped, 20 errors. The errors are fixture setup errors (no temporary directory, the disk filled up during the run), not assertion failures. The ad-hoc browser checks above cover the same gear behaviour and passed.
- `test_0054_shared_note_relative_age.py`, `test_landing_page_phone_width.py`, `test_0054_index_page_chrome.py`: not run (no usable temp directory).
Please re-run these three files and the first one after space is freed; the orchestrator should treat the verdict as conditional on a clean run. The implementer reports 28, 8, 12 and 3 passes respectively.
