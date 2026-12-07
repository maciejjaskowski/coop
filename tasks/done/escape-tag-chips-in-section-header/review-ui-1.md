# UI review 1: escape-tag-chips-in-section-header (HEAD 59b3646)

Verdict: APPROVED

Method: two throwaway hubs (fix worktree on 8281, `upgrade` baseline on 8282, temp INTERACTIVE_DOCS_DATA, stopped by PID; hub 8161 untouched). Chromium via Playwright at 1440, 768, 375 px. Tags seeded into state.json (tags from the editor are comma-split, so payloads with commas need seeding). Screenshots: `tasks/review/escape-tag-chips-in-section-header/screenshots/review-ui-*.png`.

## Results (fix branch)
- Hostile tags (`<img src=x onerror=...>`, `" onfocus=... autofocus="`): chips show the literal text. 0 injected img/onerror/onfocus elements. `window.__p`/`__q` stay unset at all 3 widths. ToC chips at 1440 show the same literal text.
- Pending echo ("zapisywanie…"), POST blocked so echo stays: `<b>x</b>` and `<img ... onerror>` shown as literal text, no execution. Amber "zapisywanie…" label visible, `+tag` still visible (review-ui-pending-*.png).
- Tag editor: opens, input holds the literal hostile string, Save/Cancel visible (review-ui-hostile-*-editor.png).
- Normal tags (bug, done, design): layout metrics identical to baseline at all widths (chip max-right 605.9 / 349.9 / 286.3 px, `+tag` position and size equal). No visual change.
- No horizontal page scroll: scrollWidth equals viewport width in every case (hostile, 200-char tag, long words, 30 tags, normal).
- Header buttons: `+tag` stays visible and clickable at every width, including with 30 tags (wraps).

## Findings (all pre-existing, identical on the `upgrade` baseline, not caused by this change)
1. LOW, No surprises: a single very long unbreakable tag (200 chars, `whitespace-nowrap`) is clipped by the section card at 375 and 768 px (chip right edge about 1478 px, page does not scroll). The user cannot read the full tag. Suggest `max-w-full truncate` plus `title`, in a separate task.
2. LOW, touch targets: `+tag` is 28 x 16 px, below the 44 px target. Unchanged.
3. LOW, tag editor popover (`w-56`, anchored left) is clipped at the right edge at 375 px when `+tag` sits far right (review-ui-pending-375.png). Unchanged.

None of these block this task; the fix is a one-call `escapeHtml` and behaves as specified.
