# Code review 1: index-phone-and-i18n-polish

Verdict: APPROVED (no blocking findings)

Checked against agents/REVIEW_CODE.md: no code comments added (template history block entries v118-v120 only); literal t() keys; en.json/pl.json keys identical (diffed); doc.html inline catalogs have both history.range_* keys; XSS: language names set through textContent, version labels still pass escapeHtml, tHtml/tMarkup used as before (ADR 0051 ok); CONTEXT.md (Language switcher) and agents/ui-inventory.md (1.1a, phone layout, banner, catalog list) in sync; test names carry adr_0054 where an ADR applies, the four resize tests are ADR "none" (ok); mutation-checked.

Findings
C1 (low nit): magic number 768 in Tailwind class strings (max-[768px]:min-h-11 ...) twice (gear in HTML, LANGUAGE_OPTION_CLASS). Tailwind arbitrary values cannot read config; either document it (done in ui-inventory) or use max-md and accept 44 px only up to 767. Does not block.
C2 (low nit): gear button classes and LANGUAGE_OPTION_CLASS repeat the same size classes; extract if a third control appears.
C3 (low nit): resize test coverage: three of four new tests also pass with the listener removed (M3 mutant killed by one test). Consider asserting the stored-choice test on a state that differs without the listener.
C4 (low nit): Implementation text of task 3 misstates the no-thread edge (see feature review F2); correct in the task file.
C5 (info): page-messages.js writePageLanguage swallows storage errors with console.warn, mirroring the existing read helper: fine.
C6 (info): the document-level Escape keydown listener only acts when the panel is open: no interference found.
