# UI review 2 - persist-drafts-across-reload (commit dce85eb)

Verdict: APPROVED.

Method: real Chrome (Playwright) on a throwaway hub, port 8182, stopped by PID.
`-m ui tests/ui/test_0017_persist_drafts.py` alone: 15 passed.

(a) Typing while a send is in flight
- Delivery held, text typed after Send, reload: box restores "first sent plus typed during flight" (nothing lost; the undelivered outbox entry is the other copy).
- Delivery slow, "NEW" typed after Send, delivery completes: box keeps "msg twoNEW" and the draft keeps "msg twoNEW". The in-flight completion does not wipe or delete the newer text.

(b) Corrupted draft value (null, [], "x", 5, {bad json, true)
- All six: no page errors, page renders, typing saves a clean {"alpha": "typing ok"} object over the bad value, Send works and clears the box.

(c) Failed send, reload, success
- Send aborted, reload: box restored with "will fail" and one failed bubble.
- Request allowed again: after retry the box is empty, draft is {}, outbox is [], one "sent" status.
- Screenshots: ui-review2-failed-then-reload-1280.png, ui-review2-after-success-1280.png.

(d) Earlier scenarios still pass: 3-box restore, hard reload, close/reopen tab, reload inside 300 ms, send one keeps the others, clear removes draft, agent reply keeps focus and text, two docs isolated, hostile text inert, localStorage blocked and quota full, viewports 375/1280/1920, no autofocus.
- Three assertions of my own script print FAIL again, same as review 1 (they are wrong expectations, not defects): "sent comment rendered once" (delivered comments are not re-rendered after reload, unrelated to this change) and two "offline send" checks (box and draft keep text until delivery, by ADR 0052).

Open from review 1, still non-blocking: text shown twice after reload with a pending outbox entry; 375 px clipping of Send is a separate layout issue.
