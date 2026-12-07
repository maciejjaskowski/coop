# UI review, round 1: sensitive-mode-keeps-drafts-in-memory (commit 95e3a6c)

Verdict: CHANGES REQUESTED

Principles checked: No lost content, No surprises, No lost communication.
Method: Chrome via Playwright, throwaway hubs 8271 (default, sensitive ON) and 8272 (INTERACTIVE_DOCS_SENSITIVE=0), temp data dirs, viewports 1440x900 and 375x800. Hubs stopped by PID. Screenshots in `screenshots/` with prefix `r1-`.

## Tests run (one file at a time, `-m ui -rs`)
- test_0052_sensitive_mode_memory_only.py: 4 passed
- test_0017_persist_drafts.py: 15 passed on rerun (1st run: 1 failed, `test_corrupted_stored_drafts_do_not_break_the_page[7]`, a flaky timing failure; I could not link it to this change)
- test_0017_offline_outbox.py: 2 passed
- test_sticky_thread_header_and_toc_scroll_spy.py: 42 passed

## Hands-on results
| Scenario | ON (8271) | OFF (8272) |
|---|---|---|
| Type comment, reload | box empty | text restored |
| Send while hub unreachable, reload | failed bubble gone, text gone | bubble back, text in box |
| Open other thread, return (split pane) | draft gone | draft restored |
| Two tabs, same doc | 2nd tab empty | 2nd tab shows text (last writer wins) |

All as ADR 0052 says, except where noted in findings. Screenshots: `r1-on-1440-1-typed.png`, `r1-on-1440-2-after-reload.png`, `r1-on-375-3-offline-failed.png`, `r1-on-375-4-offline-after-reload.png`, `r1-off-*`, `r1-on-nav-back.png`, `r1-off-nav-back.png`.

## Findings

### F1 (high): the offline banner tells a false thing in sensitive mode. Violates No surprises, No lost communication
With mode ON, I sent a comment with the hub unreachable. The red banner (doc.html line 3983) says: "Sending failed. 1 message is not sent yet; saved in this browser, retrying automatically." (see `r1-on-375-3-offline-failed.png`; same at 1440). In sensitive mode the entry is only in memory. One reload removes it (`r1-on-375-4-offline-after-reload.png`: no bubble, empty box, no message). The user is told "saved in this browser" and then loses the comment with no warning. ADR 0052 accepts the loss, but it does not accept a message that promises the opposite. The user cannot trust that the message will reach the agent, and cannot know it must keep the tab open.
Required: when SENSITIVE_MODE is on, change the text, for example "not sent yet; kept only until you close or reload this page, retrying automatically. Use copy text to keep it." Add a UI test that checks the banner text in both modes.

### F2 (medium): nothing tells the user that Drafts are not kept. Violates No surprises
The only sign is the existing amber badge "Sensitive information" in the thread header (`r1-on-1440-1-typed.png`). It is visible at both widths, but it was built for another purpose and does not say that typed text is lost on reload or when the thread is closed. A user who typed a long comment and presses reload sees an empty box with no explanation. Neither the task nor ADR 0052 requires a notice, but "No surprises" does. Required: a short, permanent hint near the comment box or in the badge tooltip/text when the mode is on (for example "Sensitive mode: unsent text is not saved"). A title tooltip on the badge is the minimum.

### F3 (medium): a Draft is lost when the user switches thread in the split pane. Violates No lost content
In the index split pane (`/?doc=slug`) I typed a draft, opened another thread and came back: the box is empty in ON mode (`r1-on-nav-back.png`), restored in OFF mode (`r1-off-nav-back.png`). Cause: `memoryStore` lives in the doc iframe, which is replaced on thread switch. The task text says "kept in memory", and a user reads that as surviving normal navigation. Required: either keep the in-memory store in the parent window (so it survives iframe reload), or state this limit in the hint from F2 and in ADR 0052. Prefer the first; it also fits the product intent (protect against disk, not against switching).

### F4 (low, informational): two tabs
In ON mode each tab has its own memory, so the second tab shows an empty box. This is consistent with the decision; no change needed, but the hint from F2 could cover it.

## Checked and fine
- ON mode writes no Draft or Outbox key to localStorage; stale keys from an OFF run are purged on page open (test plus manual).
- OFF mode behaves as before at 375 and 1440; the send button, banner and failed bubble fit at 375.
- "retry now" and "copy text" actions stay visible in the failed bubble, so the user has a manual rescue path.

## Note
Template v61 collision with another branch is handled at merge; not a finding. I changed no code and staged or committed nothing.
