# UI review round 1: raise-tag-button-touch-target (commit 4379f41)

Verdict: CHANGES REQUESTED

## Method
- Two throwaway hubs, temp data dirs: new (this worktree, port 8231, PID 31840) and `upgrade` baseline (port 8232, PID 31848). Both stopped by PID.
- Playwright + Chrome. Docs with 0 tags, 3 tags, one very long tag, long tag + 2 short tags.
- Real `getBoundingClientRect` boxes at 1440, 1280, 768, 375. Same numbers read on `upgrade` for comparison.

## Findings
1. FAIL (touch target at 768). The rule says >= 44 px at <= 768 px. At a 768 px viewport the `+tag` box is still 27.7 x 16 px. Cause: Tailwind `max-md:` means max-width 767.98 px, so exactly 768 px is not covered. Fix: use a custom `max-[768px]:` variant (or a media query `(max-width: 768px)`) for the four classes.
2. PASS at 375: `+tag` is 44 x 44 px for 0 tags, 3 tags, long tag, long mix. Baseline was 27.7 x 16.
3. PASS desktop unchanged: at 1440, 1280 and 768 every button box, chip box and header box is equal to `upgrade` (for example 1440, 3 tags: button 584.2 / 27.7x16, header 293..1403 x 28 in both).
4. PASS no overflow: documentElement scrollWidth equals viewport at 1440, 1280, 768, 375, also with the tag editor open at 375.
5. PASS header at 375: section header grows (28 -> 44 px with 0 tags, 64 -> 80 with 3 tags, 140 -> 156 with a long tag). The long tag wraps inside the card (chip 301 px wide, same as baseline). No clipping. With a long tag the `+tag` button goes to the next row, after the short chips (see longmix screenshot). It looks fine.
6. PASS neighbour chips: chip boxes are identical to baseline. The button does not overlap them. Chips are inert text, so their 20 px height is not a touch target.
7. NOTE (pre-existing, not in this diff): `+tag` text colour is rgb(148,163,184) (slate-400) on white, about 2.6:1, below 4.5:1. Not changed by this commit. Suggest a follow-up task (for example text-slate-600).
8. NOTE focus: keyboard focus shows the browser default ring (outline auto 1px). It is visible, not a regression. See `review-ui-375-focus.png`.

## Screenshots (screenshots/)
- review-ui-375-3tags.png, review-ui-375-0tags.png, review-ui-375-longtag.png, review-ui-375-longmix.png
- review-ui-768-*.png, review-ui-1440-*.png (all four cases)
- review-ui-old-375-3tags.png, review-ui-old-375-longtag.png (baseline)
- review-ui-375-focus.png, review-ui-375-editor-open.png

Only finding 1 blocks approval.
