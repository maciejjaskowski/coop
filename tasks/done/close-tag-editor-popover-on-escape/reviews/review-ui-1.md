# UI review 1: close-tag-editor-popover-on-escape (commit bb1a979)

Method: real Chrome (channel chrome) via Playwright, throwaway hub on an ephemeral port with a temp data dir, doc with 3 sections and 2 tags on the first. Viewports 1440, 768, 375. Screenshots (open, after Escape): `screenshots-ui/{1440,768,375}-{open,after-escape}.png`.

## Behaviour (all pass at 1440, 768 and 375)
| Check | Result |
|---|---|
| Escape closes the open popover | pass |
| Focus after Escape | on the `+tag` button (visible ring) |
| Keyboard path: focus +tag, Enter opens, Escape closes, focus returns | pass |
| Click outside (thread bar and page body) closes | pass |
| Click inside (input) keeps it open | pass |
| Text typed, then click outside: popover hides, typed value stays in the input | pass (no loss) |
| Cancel closes; second +tag click closes | pass |
| Horizontal overflow, closed and open | 0 px at all three widths |
| Popover inside viewport | yes (224 px wide at 768/1440; 359 px at 375, left 8, right 367) |

## Touch targets and contrast
- 375: +tag 44x44, Cancel 44x44, input 341x44. Pass.
- 1440: +tag 27.7x16 (below 24 px height), Cancel 41x24, input 206x26. +tag is a known pre-existing item.
- 768 (exactly): +tag 27.7x16; owner-pending, non-blocking per brief.
- Focus ring: Chrome default (auto, 1px, rgb(0,95,204)), visible on +tag after Escape. Pass, but thin.
- +tag text is slate-400 on white (about 2.6:1, below 4.5:1). Pre-existing, not changed by this task.

## Non-blocking observations
1. Two tag editors can be open at once: opening +tag on section A, then +tag on section B leaves both open, because the +tag button stops its own click. Escape closes both. Consider closing others in `toggleTagEditor`. Not in the acceptance criteria.
2. Template header still says "version: 83" while the comment block says v84 (known, non-blocking).
3. Pre-existing: +tag height 16 px at desktop and 768 px (known).

## Verdict
No blocking findings. All three acceptance criteria hold in real Chrome at all widths, with no regression to Cancel or +tag toggle and no overflow.

APPROVED

1. Escape, outside click, inside click, Cancel and +tag toggle verified at 375/768/1440.
2. Optional follow-up: close other open editors when one opens.
3. Optional follow-up: +tag desktop/768 size and slate-400 contrast (pre-existing).
