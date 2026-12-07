---
ui_principle: No surprises
adr: [0017]
findings: [A-09]
severity: medium
---

# Sent comment rendering: line breaks and readable time

## Problem
A sent comment shows at once, which is good, but its line breaks are lost and its timestamp is a raw ISO string. The user sees a different text from what they wrote, and the time is hard to read.

## Evidence
- A-09: tasks/review_ui/screenshots/a-aftersend-1280x720.png

## Acceptance criteria
- [ ] Line breaks typed by the user are shown in the pending bubble and in the confirmed bubble (white-space: pre-wrap or equal).
- [ ] The time is shown in local time in a short form (for example "14:32", or "yesterday 14:32"); the full ISO value is in the tooltip.
- [ ] The language follows the user's i18n setting (PRD 4.5).
- [ ] Rendering of a pending and a confirmed comment is identical, except for the status label.

## Test plan
- UI suite: Playwright sends a 3-line comment, asserts 3 visible lines in the bubble and a time that does not match the ISO pattern.
- Unit test of the time formatter with a fixed clock and time zone.

## Notes
- The status label text itself is handled in offline-outbox-and-honest-send-status.

## Implementation

What changed (`_template/doc.html`, `tests/ui/test_0017_sent_comment_rendering.py`, ADR 0017 proposed amendment):
- `bubble()` renders the owner's text with marked `breaks: true`, so typed line breaks show in pending and confirmed bubbles alike (same code path).
- New `formatCommentTime(iso, now, locale, timeZone)` (Intl): "14:32" today, "yesterday 14:32" / "wczoraj 14:32", "Mar 1 14:32" older. The header uses a `<time>` element with the ISO value in `title`/`datetime`.
- Language: `localStorage["interactive-doc-lang"]`, fallback `navigator.language`. The i18n layer of PRD 4.5 does not exist yet; this key is a choice for the owner to confirm.

Decisions: line breaks via markdown `breaks` (not `pre-wrap`) so markdown still works; applied to all `who === "you"` entries; Claude replies unchanged. Date format for older days is "month day time".

Verified: UI test (Playwright, skipped when Playwright is missing; run with a venv that has it) passes: formatter with fixed clock and zone, 3-line comment gives 2 `<br>`, time has no ISO pattern, ISO in tooltip. Full suite: 221 passed, 1 skipped. Real browser on port 8208.
Screenshots: `tasks/review/sent-comment-rendering/{before,after}-{pending,confirmed}-1440x900.png`.
Not verified: confirmed bubble in screenshots is still pending (no agent reply), so the confirmed state is covered by the shared code path only.

## Review

- Feature reviewer: approved.
- Code reviewer: approved.
- UI reviewer: approved.
- Merge commit: 4131281.

### Follow-ups

- Rename `DEFAULT_LOCALE` to `DEFAULT_UI_LANGUAGE`.
- The i18n key `interactive-doc-lang` is provisional; the human must confirm it.
