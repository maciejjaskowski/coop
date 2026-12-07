# Feature review 1: show-sensitive-note-in-sticky-thread-bar (commit 9db7295, template v89)

Acceptance criteria (ADR 0052, sensitive mode):
1. Note visible while typing far down a long thread: met. `#sensitive-note` sits in row 2 of the sticky `#thread-bar`. Probe in Chrome at 375/768/1440 with a 12-section thread scrolled to the end: note at y 30-50 px, fully visible, not truncated.
2. 1440/1280/768/375, no overlap with title or badge, no horizontal scroll: met. Bar stays 56 px; title, section and toc select (row 1) do not overlap the note (row 2). The badge is in the page header, not the bar. 1280 covered by the test only. No horizontal scroll at any width.
3. Mode off: note hidden: met (probe and test).

Extras checked: pl/en switch updates the note text; backend 386 + scripts 111 + bridges 91 pass (7 token_usage failures inside the sandbox pass 9/9 outside it).

Findings:
1. Non-blocking: with a very long purpose line at 375 px the purpose shrinks to about 50-100 px ("This is ..."). The task says the purpose truncates first, so this is by design.

APPROVED
