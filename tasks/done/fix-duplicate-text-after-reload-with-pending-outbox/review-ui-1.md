# UI review 1: fix-duplicate-text-after-reload-with-pending-outbox

HEAD bc1ba2d. Throwaway hub on 8299 (sensitive off), stopped by PID. Viewports 1440, 768, 375. Chrome via Playwright; POST `/api/comment` aborted to force the failure.
Screenshots: `screenshots/review-ui-<width>-<step>.png` (steps 1 failed before reload, 2 after reload, 3 reload with new draft, 4 after retry, 5 reload after retry).

## Verdict: APPROVED

## Results (identical at 1440, 768, 375)
| Step | Box | Failed bubble | Result |
|---|---|---|---|
| 1. Send fails, before reload | holds the text | text + "not sent, will retry", `retry now`, `copy text`; red banner "1 message is not sent yet; saved in this browser" | text twice (known limitation) |
| 2. Reload | empty | 1 bubble, same banner and actions | text shown once: PASS |
| 3. Type new draft B, reload | draft B only | 1 bubble with text A | both visible, distinguishable: PASS |
| 4. `retry now` | draft B stays | bubble becomes "sent, waiting to be read" (amber) | PASS |
| 5. Reload after retry | draft B only | no failed bubble; comment A stored once on the hub (comments.jsonl count 1) | no duplicate: PASS |

Principles:
- No lost content: PASS. Failed text survives reload in the bubble; new draft survives; nothing lost.
- No surprises: PASS. The red bubble with banner plus actions marks "unsent", the box marks "being written". Text in the box is never silently the same as the bubble after reload.
- No lost communication: PASS. Banner and bubble status stay accurate after reload.
- At first glance: PASS. At 375 the bubble wraps cleanly; actions stay on one line under the name.

## Findings (ranked)
1. LOW (accepted limitation, judged): before any reload, the failed text is in the box AND in the bubble (step 1 screenshots). Confusing? Mildly. The red bubble is labelled "not sent", the box looks like a normal draft, so a user may press Send again and make a second Outbox entry (a real double-send risk). It also is inconsistent with the post-reload state, where the box is empty. Suggest a follow-up: clear the box when the entry enters the Outbox (the Draft is then safe in the bubble). Not blocking; the task states it as out of scope.
2. LOW (hidden-text rule, noted by author): if the user edits the box back to exactly the entry text, it is dropped on reload. Acceptable; the text is still in the bubble.
3. INFO (pre-existing, not this change): a sent comment is not rendered in the thread after a reload even without any failure (checked on a plain send: visible before reload, 0 occurrences after). Stored on the hub. Outside this task, but worth a separate look under "No lost content" / "No surprises".

No blocking findings.
