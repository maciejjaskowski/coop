# UI review 1: soften-wrapped-chip-radius-in-contents-panel (commit 0960446)

Verdict: APPROVED (no blocking finding; 3 non-blocking follow-ups).

Method: throwaway hub (uvicorn, ephemeral port, temp data dir), seeded doc with 5 sections (short tags, very long ASCII and Polish tags, status Finished/Queued, silent status "agent silent for 10 min" via patched /api/state), Google Chrome via playwright, languages en and pl, widths 1280, 1440, 1920, 768, 375. Raw metrics: `screenshots/metrics.json`.

## Results
| Check | Result |
|---|---|
| Wrapped chip shape (120 px and 60 px tall tag chips) | rounded rectangle, radius 10 px = half of 20 px line height, at 1280/1440/1920, en and pl (`toc-*.png`) |
| One-line chip shape (status, silent, tag; h = 20 px) | pill, radius 10 px = h/2 |
| Text clipped | no: scrollWidth = clientWidth for all 13 chips; long tag breaks inside chip |
| Overflow | none: chip right edge <= 239 px of 256 px panel; page and panel horizontal overflow = 0 at all widths |
| 768 and 375 | contents panel hidden, no horizontal overflow (`page-*-768.png`, `page-*-375.png`) |
| Consistency | status, silent and tag chips share height, font and radius; heading chips (`rounded-2xl`, 16 px) are a separate component, slightly rounder when wrapped |
| Contrast | tag and status chips 6.4 to 8.4:1; silent chip 4.34:1 (see finding 1) |
| Focus | toc chips are not interactive, no focus change in this commit; not applicable (`focus-en-1280.png` shows the page after tabbing) |

## Findings
1. Non-blocking, pre-existing, not from this diff. The silent-status chip (`text-slate-500` on `bg-slate-100`, 9 px) has contrast 4.34:1, below 4.5:1. Follow-up: use `text-slate-600` for `SILENT_STATUS_CLS` (also used by the section-header silent badge).
2. Non-blocking, pre-existing. In `pl`, the status chips ("Finished", "Queued") and the silent chip ("agent silent for 10 min") stay in English (`IMPLEMENTATION_STATUS` labels and `silentText` are not in the message catalog, ADR 0054). Follow-up task.
3. Non-blocking, known. The chips have 9 px text and a 20 px line height; the exact 768 px touch-target point is the known issue and is not blocking. The chips are not controls, and the panel is hidden below 1280 px.

Not blocking: very long tags break mid-word (`break-all`, ADR 0051); this is intended.

## Screenshots
`screenshots/toc-{en,pl}-{1280,1440,1920}.png` (panel), `screenshots/page-{en,pl}-{1280,1440,1920,768,375}.png` (full page), `screenshots/focus-en-1280.png`. The developer's own `wrapped-chip-*.png` are untouched.
