# UI review 1 - persist-drafts-across-reload (commit ff172b9)

Verdict: APPROVED (no blocking items; 3 non-blocking notes).

Method: real Chrome via Playwright against a throwaway hub on port 8181 (stopped by PID).
`-m ui tests/ui/test_0017_persist_drafts.py` alone: 7 passed.

## Scenario results (all PASS)
1. 3 boxes typed, reload: all 3 restored (multi-line kept). Hard reload (cache disabled) and close/reopen tab: restored.
2. Type then reload inside 300 ms: text kept ("draft AXYZ"), pagehide flush works.
3. Send one box: only its draft removed; others stay after reload; sent box is empty.
4. Clear a box: its draft entry is removed at once.
5. Agent reply arrives while typing: reply shown, focus stayed in the box, text kept, typing continued.
6. Two docs: separate keys, no leak either way.
7. Hostile text `<img src=x onerror=...><script>`: restored verbatim as text, no execution, no img element.
8. localStorage throws (SecurityError) and setItem quota error: no page errors, Send still works.
9. Offline then Send: comment shows as failed Outbox entry; box and draft keep text until delivery (existing Outbox behavior). New draft typed offline stays stored. After going online: delivered, box and draft cleared.
10. Viewports 375, 1280, 1920: no horizontal overflow, restored box fits and auto-grows.
11. No auto-focus on restore (activeElement = BODY); keyboard typing into a restored box works.

## Non-blocking notes
1. Reload while an Outbox entry is pending shows the text twice: restored in the box and as a failed bubble. Both clear on delivery. A second Send would duplicate the comment. Consistent with ADR 0052 ("deleted when hub confirms"); consider a hint later.
2. Delivered ("sent") comments are not re-rendered after reload until the agent handles them (reload showed only the failed bubble). Not caused by this change; not verified on the base commit.
3. At 375 px the section card clips the Send button and the "Needs changes" chip. Layout issue outside this task.

## Screenshots (tasks/review/persist-drafts-across-reload/, not committed)
- ui-review-restored-375.png, ui-review-restored-1280.png, ui-review-restored-1920.png
- ui-review-offline-sent-1280.png
- ui-review-reload-pending-outbox-1280.png
(Task's own before/after-reload-1280.png kept.)
