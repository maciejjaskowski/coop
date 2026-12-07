# Code review 2: fix-landing-page-horizontal-scroll-at-375

Commit a040c11, per agents/REVIEW_CODE.md.

- Code comments: none added.
- Magic constants: `PHONE_LAYOUT` is a named constant. The 767 px value is in its query string and equals Tailwind v3 (CDN) `max-md` (max-width 767 px), so the JS and the `max-md:w-11` class change at the same width. Test values are named (TOUCH_TARGET_PX, LONG_TITLE, selectors). No config.yaml need for a CSS breakpoint.
- XSS: no new HTML injection; `selectDoc` only calls `applyLeftPaneCollapsed(true)`. Test title is static.
- agents/ui-inventory.md section 1.1: in sync (phone layout, 44 px toggle, not persisted, 768+ unchanged); re-wrap done.
- agents/coop-api.md, agents/architecture.md: no change, in sync.
- Tests: all five UI files pass, backend 370 passed; mutation check fails the 2 new tests as expected.

Findings (non-blocking):
1. The 767 px value exists twice (JS query and Tailwind `max-md`). If Tailwind changes the breakpoint (v4 uses 767.98 px) they could drift. Optional: name the value in a shared place or add a test at 767/768 px.

APPROVED
