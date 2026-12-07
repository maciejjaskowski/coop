# UI review, round 1: expire-stale-sent-comments-in-outbox (commit faab2cf)

Implementer screenshots viewed: `screenshots/after-stale-375.png`, `after-stale-1440.png` (and the before images). Own run (temp copy of HEAD, real Chromium, seeded stale entry, own ephemeral hub): `screenshots/review-ui-mine-375.png`, `-768.png`, `-1440.png`.

## Measurements (getBoundingClientRect, same at 375, 768 and 1440)
| Control | Size (CSS px) | Needed |
|---|---|---|
| retry | 26.7 x 20 | >= 44x44 at <= 768, >= 24x24 desktop |
| discard | 40.8 x 20 | same |
- Horizontal overflow: none at 375, 768, 1440 (scrollWidth - clientWidth = 0).
- Focus: keyboard focus on "retry" gives `outline: auto 1px`: visible (browser default ring, thin).
- Layout: at 375 the label wraps ("sent, but not read by the agent / yet retry discard"); the buttons sit on the second line, close together (gap ~ 4 px), so a tap can hit the neighbour.

## Findings
1. (high, Touch target principle) "retry" and "discard" are 11 px underlined text buttons, 20 px high at all widths. At 375 and 768 they are far below 44x44, and they are next to each other with only `ml-1` spacing. Give them a hit area of at least 44x44 at <= 768 px (padding, `min-h-11 min-w-11`, or a separate row of real buttons), and at least 24x24 on desktop (retry is 26.7 wide, passes width but not height 20).
2. (medium, contrast) The stale label and buttons are `text-red-700` (#b91c1c) inside a bubble with `opacity-70`. Effective colour about rgb(206,96,96) on white = about 3.8:1, below 4.5:1 for 11 px text. The stale entry needs full opacity for its status text and buttons (keep opacity only on the comment body), or a darker colour. The "retry" and "discard" actions must not look disabled.
3. (low) Focus ring is the 1 px default; with the small targets it is hard to see. After fixing finding 1, give the buttons an explicit `focus-visible` ring.
4. (low, honest status) The text "sent, but not read by the agent yet" is clear. At 375 it wraps with "yet" orphaned before the buttons; put the actions on their own row at narrow widths.

Positive: stale state is distinct from `sent` (red vs amber), the comment text is kept and readable, no overflow, the yellow left border remains.

Verdict: CHANGES REQUESTED
