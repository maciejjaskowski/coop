# Code review 2 - localize-shared-note-section-title (0e1156e)

Verdict: CHANGES REQUESTED

Findings
1. Test gap on escaping (ADR 0051) in the new render path. Mutant "remove escapeHtml around localizedSectionTitle(...) in searchMatchHtml" survives (19 passed, twice). The code is escaped today, but no test locks it. Fix: add one test in test_0054_shared_note_section_title.py (ADR-numbered name) that renders a search hit with section_title like `<img src=x onerror=...>` and asserts no `img` element is created and the text shows literally.
2. Docs (non-blocking, small): `agents/ui-inventory.md` list for `shared_note.section_title` names section, contents list, select, thread bar, evidence links, resolve error but not history search hits. Add them.

Passes
- No new code comments (template history block only).
- No magic constants: `SHARED_NOTE_DEFAULT_TITLE` named; `SHARED_NOTE_SECTION_ID` reused.
- Literal t() keys; key exists in en and pl.
- Escaping: all HTML uses wrap `escapeHtml`; thread bar and resolve error use `textContent`.
- All call sites of `sectionTitle`/`localizedSectionTitle` reviewed.
- Test names and file carry ADR 0054.
- Template v109 vs v110: not a finding.
- Backend 501, tach clean, UI file 19 passed.
