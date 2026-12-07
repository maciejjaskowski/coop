# Code review round 2: dismiss-failed-save-toast-for-resolve-toggle (0db6eb4 on 8d52485)

Verdict: APPROVED

1. Round-1 request (1), pin 8 s: MET. Test now runs the clock 7900 ms (toast still present) then 200 ms more (toast gone). Mutation 8000 -> 5000 in a git-archive copy: 3 of 21 fail (all widths of the auto-dismiss test). The clock is paused at a fixed lead so run_for is deterministic.
2. Round-1 request (2), pl label: MET. New test switches to Polish, triggers a failed save, asserts aria-label == "Zamknij". Mutation hardcoding "Dismiss": 3 of 21 fail (all widths of the catalog test).
3. Dead branch `if (!message) return;` removed: no regression. The only caller of setResolveSaveError is setSectionResolved, which passes resolveSaveFailedMessage(sectionId). That returns a template string with a non-empty suffix constant, so it is never empty.
4. No code comments added in the diff (the HTML comment at doc.html:689 pre-exists). Named constants used: CLOCK_PAUSE_LEAD_S, AUTO_DISMISS_JUST_BEFORE_MS, AUTO_DISMISS_JUST_AFTER_MS, POLISH_BUTTON, POLISH_DISMISS_LABEL. Old unused constants removed.
5. Test runs, sandbox off, one file at a time: test_0053_failed_save_toast_dismiss.py 21 passed; test_0053_resolve_section_action.py 20 passed; test_0054_message_catalog.py 10 passed. No skips.
6. Minor, non-blocking: the 7900/200 literals encode 8000 split around the boundary; acceptable, they are named and the mutation check proves they bind.
