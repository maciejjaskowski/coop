# Code review 2 - head 8f2a02f

Result: CHANGES REQUESTED (small).

## OK
- Template version 55 and v55 log entry present. No new code comments.
- renderPinnedNote focus restore: correct. reviewSharedNoteProposal collapses first: correct.
- Pinned note and proposal preview use renderMarkdown (sanitizeHtml via DOMPurify, 42c5f4e). Pinned preview line and diff output use escapeHtml via diffRunsHtml. No new unsafe sink.
- pytest: 283 passed, 1 skipped. tach OK. UI tests not run (no playwright in venv).

## Required
1. _template/doc.html:566 `[data-section-id="notatka-wspolna"]` repeats the literal of SHARED_NOTE_SECTION_ID (line 1920). Use a class on the section, or set scroll-margin-top from JS using the constant.
2. _template/doc.html:565 `@media (max-width: 1024px)` is a bare number. Tailwind lg breakpoint is 1024px, but it is not named. Name it in the version header or a CSS comment-free custom property is not possible in @media: use Tailwind `max-lg:` utilities, or accept and document in ui-inventory. Also the 25vh cap has no test.
3. tasks/review/pin-shared-note-and-clearer-proposal-diff.md:36,40 stale: says "(4 tests)" (now 6) and "max 40vh" (25vh below 1025px; 6rem clearance). Update.
4. agents/ui-inventory.md:614-620: add the 25vh narrow cap, --pinned-note-clearance, focus restore, and that Review collapses the bar.

## Pre-existing (not this task)
- On upgrade (42c5f4e) the header changelog has NO entry for the sanitize change (v54: sanitizeHtml, DOMPurify, ADR 0051). Only code at doc.html:749 mentions it. Add a v54 entry on upgrade separately. This task renumbered itself to v55 and so the gap sits between v53 and v55.
