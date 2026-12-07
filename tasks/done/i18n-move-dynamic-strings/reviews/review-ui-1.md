# UI review 1: i18n-move-dynamic-strings (commit 36580d0)

Verdict: APPROVED

Method: throwaway hub (data dir under $TMPDIR, ephemeral port), real Chrome via Playwright, en and pl, 375/768/1440 px. Screenshots and raw log: `screenshots-ui/` (re-captured after a concurrent run overwrote the first set; measurements below come from the first run log). I looked at en and pl at 768 and 375 myself.

## Checked and passing
- Failed send: banner, "not sent, will retry / retry now / copy text" and pl equivalents render at all widths; label colour rgb(185,28,28) on white (about 6:1).
- Search failed panel: "Search failed." / "Wyszukiwanie nie powiodło się." at all widths.
- Status chips: Queued / W kolejce; live switch updates them without reload.
- Metrics titles, pl plurals: 1 błąd, 2 błędy, 5 błędów, 22 błędy (correct); en 1 error / 2, 5, 22 errors.
- Heading "Changes from Version 1 to Current" / "Zmiany od Wersja 1 do Bieżąca".
- "connecting…" / "łączenie…" before first poll; "live" / "na żywo" after.
- Live language switch: cache title, chips, failed-send row, metrics titles all refresh.
- No raw catalog keys in page text; horizontal overflow 0 px before and after switch, all widths, both languages.
- Focus: keyboard Tab on "retry now" / "ponów teraz" shows a visible ring (1px auto, rgb(0,95,204)).
- Contrast: chips 6.37:1; metrics rows 4.76 to 10.35:1; warning glyph 3.67:1 (graphic, 3:1 rule).
- Saving indicator ("zapisywanie…"): covered by the automated test only; my live attempt could not open the tag editor after a failed send, so I did not view it.

## Blocking findings
None.

## Non-blocking findings
1. Search-failed panel is not re-rendered on language switch (keeps old language after pl<->en). Transient, low impact; follow-up like the cache-title fix.
2. "Previous versions (N)" (`_template/doc.html` line 2324) stays English in pl, next to the translated history heading. Not in added scope; follow-up key `history.previous_versions` with plural.
3. "Notatka wspólna" stays Polish in en (known `SHARED_NOTE_SECTION_TITLE` follow-up).
4. Polish grammar: "Zmiany od Wersja 1 do Bieżąca" should be "od wersji 1 do bieżącej" (needs inflected label keys).
5. Touch targets (pre-existing styles): "retry now"/"copy text" 52x20 and 51x20 px (pl 67x20, 64x20), below 24 px desktop and 44 px touch; history checkboxes 13x13 px. Spacing separates neighbours; report only.
6. Contrast: "Metrics"/"Metryki" heading and legend 2.56:1 (slate-400). Pre-existing, below 4.5:1.
7. Known, not re-reported: exact-768 px touch-target point, template version number clash.
