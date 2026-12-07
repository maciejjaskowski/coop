# UI review 1: show-sensitive-note-in-sticky-thread-bar (commit 9db7295)

Method: real Chrome via Playwright, throwaway hub on an ephemeral port (not 8123/8161), 375/768/1440, 12-section thread scrolled to the end, long document title, long purpose line, mode on and off, pl and en.

Results:
- Note visible in the bar at every width, never truncated (en width 231 px, pl 284 px at 375). No overlap, no horizontal scroll, bar height 56 px in all cases.
- Mode off: note hidden, bar unchanged.
- pl/en switch: note text updates at once.
- Long title: title truncates in row 1 (ellipsis); the toc select keeps its place.
- `#toc-select` works at 375 and 768 (selecting a section scrolls and updates the breadcrumb; hidden at 1440 by design).
- Touch target of `#toc-select` at 375 and 768: about 28 px high (about 29 px with the mode off, same classes; unchanged by this task). Below 44 px: pre-existing, non-blocking. The exactly-768 px point is non-blocking.
- Contrast: note colour rgb(180,83,9) on white is about 5.0:1 (at least 4.5:1).
- Focus: `#toc-select` shows a focus ring (`:focus-visible`, auto outline).
- UI tests: test_0052_sensitive_note_in_thread_bar 13 passed; test_0052_sensitive_mode_memory_only 11 passed; test_0054_language_switcher 14 passed; test_sticky_thread_header_and_toc_scroll_spy 42 passed on rerun.

Findings:
1. Non-blocking: `#toc-select` is about 28 px high at 768 px and below (pre-existing). Follow-up task suggested.
2. Non-blocking: at 375 px with a long purpose line the purpose gets only 50-100 px; by design (the purpose truncates first).

APPROVED
