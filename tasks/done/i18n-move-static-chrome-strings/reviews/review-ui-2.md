# UI review 2: i18n-move-static-chrome-strings (rework a54941f, ADR 0054)

Method: real Chrome (Playwright, channel chrome), throwaway in-process hub on an ephemeral port (not 8123/8161). en and pl at 375, 768, 1440, switching pl->en->pl and en->pl->en, live and with the hub stopped (failed send). Screenshots and per-combination JSON in `screenshots-ui-2/` (`<lang>-<w>-live|offline|offline-switched-from-*|switched-from-*.png`, `audit-<lang>-<w>.json`).

## Round-1 blockers
1. Offline banner: translated in pl at all widths (`pl-375-offline.png`: wraps in 3 lines inside the red bar, no clipping); follows the switch both ways while offline; plural forms correct.
2. Tasks widget (4 statuses): pl summary and badges translated, en equal; redrawn on switch both ways (`pl-1440-live.png`).
3. Attach-image title: refreshed on switch both ways, no stale titles.
4. `#status`: translated and redrawn on switch, also in the disconnected state.

## Checks
- No horizontal overflow (scrollWidth == innerWidth) in any of 6 combinations, in live, offline, switched states; no off-screen or clipped buttons/banner/tasks widget; no raw keys, no `undefined`, no page errors.
- Polish plurals/longer labels: banner wraps, toolbar wraps at 375, tasks badge "Do przeglądu" is longest and still fits; long task names ellipsize (as in en).
- Focus: first Tab stop shows a 2px outline (en, buttons) or the search input focus ring (pl); visible.
- Non-blocking, unchanged from round 1: touch targets at exactly 768 px, pre-existing touch/contrast items, "Notatka wspólna" backend title in en, template v84 vs upgrade.
- Implementer did not look at pl screens; I did (`pl-375-offline.png`, `pl-1440-live.png`): fine.

## Verdict
APPROVED
