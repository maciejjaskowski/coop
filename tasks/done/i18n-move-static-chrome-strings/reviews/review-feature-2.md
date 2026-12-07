# Feature review 2: i18n-move-static-chrome-strings (rework a54941f, ADR 0054)

Scope: the 4 blocking findings of review-ui-1.md. Checked in real Chrome (Playwright, in-process throwaway hub on an ephemeral port), pl and en, 375/768/1440, switching both directions.

- Offline banner: pl "Nie można połączyć się z hubem. 1 wiadomość nie została jeszcze wysłana; zapisana w tej przeglądarce, ponawiam automatycznie." after a failed send; switch to en gives the English text; back to pl gives Polish again. Plural forms pl one/few/many/other checked for 1, 2, 5, 12, 22, 25 (1 wiadomość; 2, 22 wiadomości few; 5, 12, 25 many): correct. Memory-only (sensitive) variant has the same four forms.
- Tasks widget with all four statuses: pl "1 nowe · 1 w toku · 1 do przeglądu · 1 gotowe", badges Nowe / W toku / Do przeglądu / Gotowe; en equivalents; both switch directions redraw the summary and badges.
- Attach-image title: all labels switch "Dołącz obraz" <-> "Attach image" with no stale ones.
- `#status`: "na żywo — v1" / "live — v1" / "brak połączenia — ponawiam…" / "disconnected — retrying…" follow the switch, including while the hub is down.
- No raw keys, no `undefined`, no page errors, drafts unaffected.
- Backend `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`: 374 passed (unsandboxed; no EPERM). scripts: 111 passed. scripts/bridges: 91 passed. UI files one at a time: static chrome 16 passed, language switcher 14 passed, message catalog 10 passed.
- Non-blocking: task names truncate more with the longer "Do przeglądu" badge (ellipsis, no overflow). Template version v84 vs upgrade: as agreed.

## Verdict
APPROVED
