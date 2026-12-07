# UI review 1: i18n-server-rendered-strings (b935c11)

Verdict: APPROVED

Method: real Chrome (Playwright, `channel=chrome`) against a throwaway hub on an ephemeral port (not 8123/8161), temp data dir. Data: groups, long Polish title, one archived thread. Screenshots and raw measurements: `screenshots-ui1/` (`measure.json` has overflow, small targets, contrast, focus for each page, language and width).

## Results
- Language: list, archive, not-found in `en` and `pl` show only that language at 1440, 768, 375; `<html lang>` is set to `pl` or `en`. Examples: `list-pl-1440.png`, `list-pl-375.png`, `archive-pl-768.png`, `notfound-pl-375.png`, `list-en-*`, `archive-en-*`, `notfound-en-*`.
- Seed sections: a thread created from the list page in `pl` shows "Ogólne" and "Artefakty" with Polish text; in `en` it shows "General" and "Artifacts" (`seed-doc-pl.png`, `seed-doc-en.png`, `seed-list-after-create-*.png`). "Notatka wspólna" stays Polish in both (known).
- Overflow: no sideways scroll on any of the 18 page/language/width combinations (`overflow: false` in `measure.json`). Polish labels (longer: "Archiwizuj", "+ Dodaj wątek", "Nowy agent? Pobierz protokół →") wrap or fit; no clipping seen.
- Focus visible: not-found link has a 2 px ring in both languages. On list and archive, controls get the browser default focus ring (`outline: auto`), so focus is visible; no custom ring.
- Tests: `tests/ui/test_0054_server_rendered_pages.py` 10 passed; `test_0049_agent_liveness`, `test_0051_*` (3 files), `test_landing_page_phone_width`, `test_style_404_page_for_unknown_doc_slug`, `test_favicon` all pass. `test_tell_user_when_slug_was_shortened::test_long_single_word_slug_does_not_overflow_the_notice` fails here, and fails the same way on a `git archive` of `upgrade` (1 failed, 5 passed). Pre-existing, not a blocker.

## Touch targets and contrast (same markup and classes as before this change, so not introduced here)
Measured, not-found page passes (button 44 px high, contrast above 4.5:1). On list and archive:
- At 768 and 375 px these are below 44 px: "New agent? Get protocol" link 16 px high, "+ Add group" 16, "+ Add thread" 16, "Archive" 42x16 (en) / 58x16 (pl), "Archived threads" link 16, archive page "Unarchive" 57x16 and "Back" link 16; inputs 38 px, "New thread" button 36 px, thread cards 42 px high. At 1440 the 16 px targets are below 24 px.
- Contrast: slate-400 text on the page background is 2.45 to 2.56:1 for the secondary links, "Archive", slugs, "No group" label, empty text; tag pill on archive page 4.34:1 at 10 px.
These exist on `upgrade` too. Polish adds width, not height, so it makes no target smaller.

## Should
1. Follow-up tasks (pre-existing, found again): raise the touch target of the list and archive text buttons to 44 px at <= 768 px (and 24 px on desktop); raise slate-400 text to slate-500 or darker for 4.5:1.
2. The three pages have no way to change language (see feature review should 1); the first visit takes the browser language.

## Nit
1. The list page applies the Polish group label ("Bez grupy") at the next redraw (3 s poll); static chrome is correct on load.
