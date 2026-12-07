---
ui_principle: No surprises
adr: [0051]
findings: []
severity: medium
---

# Disable GFM strikethrough in rendered markdown

## Problem
`renderMarkdown()` renders `~~text~~` (and `~text~`) as struck-through text. Pi replies that contain tildes looked like deleted or wrong answers. The owner decided to turn strikethrough off and keep the rest of GFM (tables, task lists).

## Acceptance criteria
- [ ] `~~a~~` renders no `<del>` and no `<s>`; the literal text `~~a~~` stays visible.
- [ ] Inline formatting inside the tildes still renders (`~~**b**~~` shows bold between literal tildes).
- [ ] Tables and task lists still render.
- [ ] Hostile HTML is still escaped or removed (ADR 0051).
- [ ] The same result for a comment, a reply and the shared note (all use `renderMarkdown()`).
- [ ] No other renderer shows markdown (landing page, archive, history and diff views checked).

## Test plan
- UI test `tests/ui/test_0051_strikethrough_disabled.py`: comment, reply and shared note with `~~a~~`; `renderMarkdown()` direct for table, task list, hostile HTML.
- Screenshots of a reply with `~~text~~`, en and pl, 375 and 1440 px.

## Implementation
- `_template/doc.html` (v101): `mdRenderer.del` returns the tildes as literal text around the parsed inline content (`~~` or `~`, taken from the token's raw text). Output still goes through `sanitizeHtml()`; no ADR change needed.
- `tests/ui/test_0051_strikethrough_disabled.py`: comment, reply, shared note, table, task list, hostile HTML inside tildes, and screenshots. 8 passed; the pre-fix run had 7 failing.
- `tests/ui/test_0051_sanitized_markdown.py` still passes (10).
- `agents/ui-inventory.md` updated. `agents/prd.md` has no strikethrough text, so unchanged.
- Other renderers: `index.html` and `archive.html` do not use marked. Only `renderMarkdown()` shows markdown.
- Screenshots: `tasks/review/disable-gfm-strikethrough-in-rendered-markdown/screenshots/reply-tildes-{en,pl}-{375,1440}.png`.
- Rework: `MARKDOWN_INLINE_MARKER` no longer strips `~~`, so the collapsed shared-note bar shows the tildes like the expanded note. `mdRenderer.del` has a named double-delimiter constant and the old string-signature fallback. New tests: collapsed bar, and tildes in a code span and fenced block stay code (10 passed). Screenshots retaken.
- Version 101 may need renumbering by the merge agent.

## Review
- Rounds: 2. Round 1: feature APPROVED, code APPROVED, UI CHANGES REQUESTED (collapsed shared-note bar still stripped `~~`; no test for it). Round 2 (fd271ac): all three APPROVED after rework (regex fix, named double-delimiter constant, old-signature fallback, new tests).
- Merge (template v101, upgrade max was 100): backend 445 passed, scripts 111 passed, scripts/bridges 91 passed; `tests/ui/test_0051_strikethrough_disabled.py` 10 passed.
- Non-blocking findings left open (follow-ups filed): the old-marked fallback shortcut always writes double tildes; no test for private notes or collapsed bar edge cases beyond those added.
- Reports: `tasks/done/disable-gfm-strikethrough-in-rendered-markdown/reviews/`.
