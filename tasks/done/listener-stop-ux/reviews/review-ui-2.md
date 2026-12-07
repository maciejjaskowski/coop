# UI review 2 - listener-stop-ux (rework commit 8f2981b)

Verdict: APPROVED.

Finding 1 of round 1 (MEDIUM, hint shown when every agent is visible) is fixed. Findings 2-5 (low) are unchanged and do not block. Template tags v117-v119 not flagged.

Method: real Chromium (Playwright), throwaway hub on an ephemeral port, sensitive mode on (`SENSITIVE True`), en and pl. Ground truth for "clipped": an agent item whose box lies outside the list's visible box (not the code's own formula). Script ran 90+ checks; 0 mismatches, 0 horizontal overflow. Data: `screenshots-ui2/matrix.json`.

Test run: `tests/ui/test_0011_0056_stop_agent_from_the_thread.py` via `scripts/ui_review_env.sh run` - 37 passed.

## Hint matches real clipping (hint shown iff an agent is cut)

| Width | Hidden (all visible) | Shown (clipped) |
|---|---|---|
| 375 | 1, 2, 3, 4 | 5, 6, 8 |
| 768 | 1, 2, 3, 6, 8, 9, 10 | 12 |
| 1280 | 1, 2, 3, 8 | 20 |
| 1440 | 1, 2, 3, 8, 20 | none clipped (20 fit in 2 rows) |

- Same results in en and pl.
- At 375 with 3 and 4 listeners the list is 100 px high in a 96 px box, yet no item is cut: the hint stays hidden (round 1 false positive gone). Same at 768 with 6 and 8.
- The brief expected "768 with 9+" clipped. With short ids ("agent-NN") 9 and 10 still fit in two rows at 768, so the hint is correctly hidden; it appears at 12. The boundary depends on id length. Not a defect.
- After stop: 375 from 6 to 1 (hint on at 6 and 5, off from 4); 768 from 10 to 1 (off throughout, correct); 1440 from 12 to 1 (off).
- Resize with 6 listeners (1440, 768, 375, 768, 1280, 375, 1440, 375, 768): hint on only at 375, off elsewhere, every time.
- 1 and 2 listeners: hint hidden at every width.

## Other checks
- Horizontal overflow: 0 at every width and count, including 375.
- Hint contrast: 7.24:1 (needs 4.5:1).
- Stop buttons: 44x44 at 375 and 768; 24x24 at 1280/1440 (compact, as designed).

## Remaining low items (unchanged from round 1, not blocking)
2. Failed-stop toast covers lower controls at 375 for up to 8 s (existing toast pattern).
3. Polish failure message wraps inside the agent id at 375.
4. Same text in `#listener-status` and the `role="status"` toast may be announced twice (unverified).
5. Pre-existing: many "Hand over from agent-NN" buttons push content down at 375.

## Screenshots
`tasks/review/listener-stop-ux/screenshots-ui2/`: `w375-n4-en.png` (hint hidden, all visible), `w375-n5-en.png` (hint shown, one cut), `w768-n*`, `w1280-n20`, `resize-375-n6.png`, plus matrix pngs.
