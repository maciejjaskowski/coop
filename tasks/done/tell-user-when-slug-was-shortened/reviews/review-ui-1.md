# UI review, round 1: tell-user-when-slug-was-shortened (commit b49f51a)

Method: throwaway pytest in `$TMPDIR` run with the repo `tests/ui` `hub` fixture (ephemeral port; hubs 8161 and 8123 and the pi bridge were not touched). Title: 60 times "word " (about 300 characters). Widths 375, 768, 1440.
Screenshots: `screenshots/review-ui-1-notice-375.png`, `-768.png`, `-1440.png`, `review-ui-1-nohyphen-375.png`.

## Measured
- Console and page errors: none at all three widths.
- The notice shows after create and hides after the next short title, at all widths.
- Wrap at 375: the notice is 335 px wide, 80 px high (4 lines, 14 px text, 20 px line height). It wraps at the slug hyphens and does not cover the title input, group input, or "New thread" button. It sits below the form (form bottom y=256, notice top y=280). It pushes the list down; nothing is covered. PASS.
- Contrast: text rgb(180,83,9) on rgb(248,250,252) is about 4.9:1. Meets AA for normal text. PASS.
- Page-level horizontal overflow at 375 is 400 px; it is also present with a short title (header), so it is not from this change.
- No-surprises principle: the user sees what happened to the address right after creating. PASS.
- Touch targets: the change adds no interactive control.
- i18n: the message is a hard-coded English literal in a template string. Same as the rest of the page; noted only.

## Findings
1. The notice has no `role` and no `aria-live` (both null). A screen reader will not announce text that appears after the form submit. Add `role="status"` (implies polite live region) to `#new-doc-notice`.
2. A slug with no hyphen overflows the notice. A 300-character single-word title ("aaaa...") gives notice `scrollWidth` 769 against `clientWidth` 335 at 375 px; the slug runs off the right edge of the screen (see `review-ui-1-nohyphen-375.png`). Add `break-all` (or `break-words`) to the notice classes.

Verdict: CHANGES REQUESTED
