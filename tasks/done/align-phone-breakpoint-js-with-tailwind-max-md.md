---
ui_principle: Consistency
adr: []
findings: []
severity: low
---

# Align the JS phone breakpoint with Tailwind max-md

## Problem
The landing page uses 767 px twice: in JS (`PHONE_LAYOUT` media query in `index.html`) and in Tailwind `max-md`. The two can drift apart.

## Evidence
Reviews of `fix-landing-page-horizontal-scroll-at-375` (batch 15), `tasks/done/fix-landing-page-horizontal-scroll-at-375/reviews/`.

## Acceptance criteria
- [ ] One source of truth for the phone breakpoint, or a test that fails when JS and Tailwind differ.
- [ ] A UI test at exactly 767 px and 768 px shows the expected layout on each side.

## Test plan
- The affected test file passes when run alone, 5 times in a row.

## Notes
- Non-blocking follow-up from the batch 15 reviews.

## Implementation
- `index.html`: removed the `PHONE_LAYOUT` media query (767 px). A hidden `#phone-layout-probe` span carries `hidden max-md:block`; `isPhoneLayout()` reads its computed display. Tailwind `max-md` is now the only definition of the phone breakpoint.
- `tests/ui/test_landing_page_phone_width.py`: new parametrized test at 767 px (list collapses on opening a thread, 44 px toggle) and 768 px (list stays, 16 px toggle).
- `agents/ui-inventory.md`: landing page phone layout text updated.
- Screenshots (thread open): `tasks/review/align-phone-breakpoint-js-with-tailwind-max-md/screenshots/landing-after-thread-click-{375,767,768,1440}.png`.
- Tests: `tests/ui/test_landing_page_phone_width.py` alone, 5 runs, 8 passed each.
- Template (`_template/doc.html`) is not changed, so no version bump.
- Known limitation: the new test already passed before the change (JS and Tailwind agreed); it guards against drift, and a drift would fail it.
- Open question: `_template/doc.html` has three CSS `@media (max-width: 768px)` rules (`.resolve-toggle`, `.language-option`, `.resolve-save-error-dismiss`) that include exactly 768 px, unlike `max-md` (767 px). The docs describe them as "768 px and below". Not changed here.

## Review
- Round 1 (ca619d0): feature, code and UI APPROVED in one round. No template change (version stays at the upgrade value, v100). Non-blocking notes: the thread list does not re-collapse on resize across the phone breakpoint; phone-width test asserts visibility without waiting for the collapse transition; one long bullet in the UI inventory.
- Reports in `tasks/done/align-phone-breakpoint-js-with-tailwind-max-md/reviews/`.
