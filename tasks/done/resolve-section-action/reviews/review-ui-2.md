# UI review 2: resolve-section-action (commit cb07c59)

Verdict: APPROVED

Method: repo `hub` fixture, bundled Chromium via playwright, throwaway test (deleted after the run), real keyboard presses. Viewports 1440x900 and 375x800. Screenshots: `screenshots/ui2-*.png` (I looked at the focus-ring one). Repo UI file: 11 passed.

## Round 1 findings

- F1 focus (fixed). Focus on Beta's button, Enter: active element is BUTTON `beta` "Unresolve". Enter again: BUTTON `beta` "Resolve". Third Enter: BUTTON `beta` "Unresolve". Same section's `button.resolve-toggle` each time, repeated more than twice. Also at 375 (Enter after Hide outdated: BUTTON `beta` "Resolve"). Screenshot `ui2-1440-1-resolved-focus.png`.
- F2 name (fixed). Button: title and aria-label "Mark this section as a Resolved section" / "Reopen this Resolved section". Chip: title and aria-label "Resolved section" (role img). The term "Resolved section" is present.
- F3 focus ring (fixed). Real Tab (26 presses) reaches the button: outline solid 2px rgb(79,70,229). Visible in `ui2-1440-2-tab-focus-ring.png`.
- F4 touch target (accepted). Button 74.6 x 24 px at 1440 (limit 24); 74.6 x 44 px at 375 (limit 44). The chip (69.7 x 20) is not interactive. The wrapped row at 375 stays about 100 px high collapsed; the trade-off was accepted in round 1 and stays documented in the task file.

## New checks

- Failed save: with the PUT aborted, and with HTTP 500, the optimistic Resolved state reverts (button back to its old label, chip count back to the old value) and focus stays on the same button. Screenshots `ui2-1440-3-failed-abort.png`, `ui2-1440-3-failed-500.png`. No message is shown (minor; state is correct).
- No horizontal scroll at 375, resolved or after Hide outdated (`ui2-375-1-resolved.png`, `ui2-375-2-hidden.png`).
- Round 1 passes (Hide outdated, reload persistence, no button on General/Artifacts/shared note) are covered by the unchanged tests, which pass.

Verdict: APPROVED
