# UI review 1: contain-long-tag-in-contents-panel-chip

Verdict: **APPROVED**

Method: real Chrome (Playwright, channel chrome), throwaway hubs (new = this worktree, old = `git archive upgrade`), temp data dirs, ports 8761/8762, stopped by PID afterwards. Doc seeded with tags `[200 x "a", "short"]` and a normal doc with `["bug","design"]`. Widths 375, 768, 1280 (xl boundary), 1440.

| Check | Result |
|---|---|
| 1440: long chip inside `#toc-panel` | chip x 45..239, panel 16..256 (OK); old: chip right edge 1129 (clipped) |
| 1280: same | identical to 1440 (OK) |
| Overflow `#toc` / panel / page at 1280 and 1440 | 0 / 0 / 0 (old: `#toc` overflow 874 px) |
| Chip text fully readable | wraps over 7 lines (194x140 px), all 200 chars visible, see review-ui-new-panel-1280.png |
| Normal short tags unchanged | bug / design chips: identical left/right/width/height (29.5x20, 42.7x20) at 1280 and 1440 vs old; only whitespace changed nowrap to normal |
| Click / hover | cursor stays pointer, no tooltip (none before either); click on chip leaves URL unchanged, no error |
| 375 and 768 | contents panel hidden (`hidden xl:flex`); no overflow of toc/panel/page (0/0/0), same as old |
| Contrast | text rgb(51,65,85) on rgb(226,232,240), about 8.5:1 (>= 4.5), unchanged |
| Touch target | chip is a 20 px high informational pill inside the contents entry (unchanged from before; the contents panel is desktop only) |
| Focus visible | no change; chip is not a separate focus stop |
| Performance | one class swap, no extra JS or re-render cost |

Minor observation (not blocking): `rounded-full` on a 7-line chip renders an oval blob; the text stays inside and is not clipped, but a smaller radius (for example `rounded-xl`) for wrapped chips would look tidier. Short chips are unaffected.

Screenshots (in `screenshots/`): review-ui-new-long-1280.png, review-ui-new-long-1440.png, review-ui-new-panel-1280.png, review-ui-new-panel-1440.png, review-ui-new-long-375.png, review-ui-new-long-768.png, review-ui-new-normal-1440.png, review-ui-old-normal-1440.png, review-ui-new-after-click-*.png.
