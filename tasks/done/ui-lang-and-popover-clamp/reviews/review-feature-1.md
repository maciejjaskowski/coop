# Feature review 1 - ui-lang-and-popover-clamp

Verdict: APPROVED

1. update-open-thread-iframe-language-on-storage-change: OK. `storage` listener on `interactive-doc-lang` (ignores other keys, removals, same language) calls the shared `redrawInUiLanguage()`; `index.html` re-renders the shown slug notice. Both tests pass; the listener mutant failed the test in 2 of 2 runs.
2. clamp-phone-tag-popover-below-sticky-thread-bar: OK. `minTop = max(margin, stickyBarsBottom() + gap)` covers `#thread-bar` and `#pinned-note`, also on the flip-above path. Test and 375 px screenshots present. Mutants (clamp removed, offset -40) failed the test in 2 of 2 runs each.
3. Backend 651 passed; `tach check` clean.
4. Note (non-blocking): tablet+ popover (absolute, anchored to the button row) can slide under the sticky bar when its button scrolls under it. Same as before, task names phone only. Recommend a low-priority P3 follow-up task, not a blocker.
