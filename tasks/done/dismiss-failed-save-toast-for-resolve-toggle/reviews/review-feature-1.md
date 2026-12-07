# Feature review 1: dismiss-failed-save-toast-for-resolve-toggle (commit 8d52485, template v89)

Checked each acceptance criterion in a real Chrome (Playwright, throwaway hub).

1. Toast goes away by itself or has a close control: MET. Both exist. Close button dismisses on click, Enter and Space. Auto-dismiss: present at 7.9 s, gone at 8.1 s (fake clock).
2. Close control at least 44x44 px below 768 px and keyboard reachable: MET. Measured 44x44 at 375 and 768, 24x24 at 1440. Reachable by Tab (test) and works with Enter/Space.
3. Message visible long enough, still announced (`role=status`): MET. 8 s for a 47-character message. `role=status` unchanged; the container persists, only children are replaced.
4. Next Resolve click clears the toast: MET (a successful next click leaves 0 buttons). A repeated failure restarts the 8 s timer.

Other checks: backend suite passes (7 token_usage failures inside the sandbox are a socket PermissionError; they pass outside it). scripts 111 passed, scripts/bridges 91 passed. UI files: test_0053_failed_save_toast_dismiss 18 passed, test_0053_resolve_section_action 20 passed, test_0054_message_catalog 10 passed.

Notes (non-blocking):
1. Task file says "Focus is not moved after the close button is used". Confirmed: after dismiss, focus falls to BODY. See the UI review.
2. Code review has open findings on test strength (see review-code-1.md); they do not change the feature behaviour.

APPROVED
