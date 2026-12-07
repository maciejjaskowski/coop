# UI review, round 2: tell-user-when-slug-was-shortened (rework c7c1475)

Method: throwaway pytest (copied into `tests/ui`, then deleted; worktree clean) with the repo `hub` fixture on an ephemeral port. Hubs 8161 and 8123 and the pi bridge were not touched. Titles: 300-character single word, and 60 times "word ". Widths 375, 768, 1440.

## Measured (all 6 combinations)
- Notice `scrollWidth` 335 = `clientWidth` 335; right edge 359 px, inside the viewport (375/768/1440). No overflow, no horizontal bleed. Computed `word-break: break-all`. PASS.
- Console and page errors: none.
- `role="status"` present. FIXED (round 1 finding 1).
- Single-word slug no longer runs off screen. FIXED (round 1 finding 2).
- Mutation: removing `break-all` fails the overflow test; removing `role` fails the role test.
- Contrast and wrap behaviour unchanged from round 1 (about 4.9:1, AA).

Verdict: APPROVED
