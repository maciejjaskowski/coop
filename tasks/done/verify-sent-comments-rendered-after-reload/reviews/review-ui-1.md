# UI review 1: verify-sent-comments-rendered-after-reload

Commit: d9d9bd4. Reviewer: UI. Real Chrome (channel chrome) via Playwright, throwaway hub on port 8461 (temp INTERACTIVE_DOCS_DATA, worktree .venv, stopped by PID). Widths 1440, 768, 375. Hubs 8161 and 8123 not touched.

## Verdict: APPROVED

The change does what the task asks. No blocking finding. Two non-blocking, pre-existing touch-target findings are listed for follow-up.

## What I did (per width)
1. Open a fresh thread, type a comment in General, press Send, wait for `data-send-status=sent`.
2. Reload at once (agent has not landed it). Count bubbles and read the status.
3. Land the comment (write it into state.json as the agent does). Watch the live page.
4. Reload again.
5. Block `POST /api/comment` and send a second comment to get a failed bubble.

## Results
| Check | 1440 | 768 | 375 |
|---|---|---|---|
| After reload: bubbles | 1 | 1 | 1 |
| After reload: status text | "sent, waiting to be read" (amber) | same | same |
| After landing (live): bubbles / `sent` labels | 1 / 0 | 1 / 0 | 1 / 0 |
| After landing and reload: bubbles / `sent` labels / text occurrences | 1 / 0 / 1 | 1 / 0 / 1 | 1 / 0 / 1 |
| Horizontal overflow (scrollWidth - clientWidth) | 0 | 0 | 0 |
| Failed bubble: "not sent, will retry" + retry now + copy text, red border, banner "Sending failed. 1 message is not sent yet..." | OK | OK | OK (actions wrap to second line, no overflow) |

Also: 6 repeats of send then immediate reload at 1440 gave a `sent` bubble each time, count 1.

Screenshots (all looked at; layout intact, nothing clipped or overlapping):
- `screenshots/review-ui-{1440,768,375}-1-after-reload-sent.png` sent bubble after reload.
- `screenshots/review-ui-{1440,768,375}-2-landed.png` after landing, live.
- `screenshots/review-ui-{1440,768,375}-3-landed-reload.png` after landing and reload. Single confirmed bubble, no status label, shows the normal "Fold" control.
- `screenshots/review-ui-{1440,768,375}-4-failed.png` failed bubble above the earlier landed bubble.

Principle checks: No surprises (sent content visible at once and after reload): holds. No lost content (comment survives reload): holds. No ghosting (honest status, amber "sent, waiting to be read", not shown as confirmed): holds. No duplicates: holds.

Note: one earlier run of my script timed out waiting for the `sent` bubble after reload on a hub I had just restarted. I could not reproduce it in 2 further full runs and 6 stress repeats, so I treat it as a setup artefact of my harness (hub restart/stale data), not a defect. A flake in the reload path is worth watching.

## Measured interactive controls (CSS px, getBoundingClientRect)
| Control | Size | Rule | Result |
|---|---|---|---|
| Send button | 66.5 x 38 (1440, 768); 66.5 x 58 (375, textarea wraps) | 24 desktop; 44 at <=768 | 1440 ok. 768: height 38 < 44, finding F2. 375 ok |
| "retry now" (failed bubble) | 52.1 x 20 (all widths) | 24 desktop; 44 touch | below at all widths, finding F1 |
| "copy text" (failed bubble) | 50.8 x 20 (all widths) | same | below at all widths, finding F1 |
| "sent, waiting to be read" label | not interactive | n/a | n/a |

## Non-blocking findings (pre-existing, not caused by this commit)
- F1 (Touch target): "retry now" and "copy text" in the failed-send bubble are 20 px high (below 24 desktop, far below 44 touch) and sit about 4 px apart, so a tap can hit the neighbour. Source: `pendingStatusHtml()` in `_template/doc.html`, from offline-outbox-and-honest-send-status. Suggest a follow-up task.
- F2 (Touch target): Send button is 66 x 38 at 768 px (needs 44). Already covered by task `raise-send-button-touch-target`.
- F3 (observation): the hub I started shows the "Sensitive information" badge by default. The task notes say sensitive mode keeping the Outbox in memory is not implemented, so a reload would still lose a `sent` comment there. Out of scope (separate task).
- F4 (observation, out of scope per task): after a failed send the text appears twice (in the comment box as Draft and in the failed bubble).
