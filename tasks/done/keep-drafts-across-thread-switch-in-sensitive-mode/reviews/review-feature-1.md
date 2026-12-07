# Feature review 1: keep-drafts-across-thread-switch-in-sensitive-mode (commit 779ff0e)

Verdict: APPROVED (with non-blocking findings)

## Acceptance criteria
1. Draft and Outbox entry survive a thread switch, lost on whole-page reload: MET. Tests 1, 2, 3 of test_0052_sensitive_mode_thread_switch pass.
2. Nothing written to localStorage in sensitive mode: MET. Test asserts no key with the Drafts/Outbox prefixes. Code: readContentJson/writeContentJson use only memoryStore when SENSITIVE_MODE.
3. Badge tooltip no longer says thread switch loses text: MET (en and pl catalogs; test 4).

## Security checks
- localStorage/sessionStorage/IndexedDB/cookies/network: the only change is the identity of the Map. No new storage API calls. Drafts are not sent to the network until the user clicks Send. PASS.
- Draft isolation: keys are `<prefix>:<DOC_SLUG>` (DRAFTS_STORAGE_KEY, OUTBOX_STORAGE_KEY) and then per section id, so thread A draft cannot appear in thread B. PASS by code reading. No test opens thread B and asserts its box is empty while A holds a draft (see F2).
- Map cleared when sensitive mode is switched off: mode is the hub env var read at start and substituted into the page, so it cannot change at runtime; a restart implies a reload and a new empty Map. With the mode off the Map is never written (readContentJson goes to localStorage). Not applicable. PASS (see F3 on creating the Map when the mode is off).
- Cross-origin parent: parentMemoryStore() wraps `window.parent[name]` in try/catch and returns null, falling back to an own Map. A cross-origin read of a property throws SecurityError, so it is caught. Duck-type check (`typeof shared.get`) ignores an unrelated same-origin parent. PASS by code reading. NOT verified by a running test: my harness (cross-origin parent faked by route on 127.0.0.1:9) was blocked by Chrome ERR_BLOCKED_BY_LOCAL_NETWORK_ACCESS_CHECKS before the doc loaded; I could not run the no-try/catch mutant. See F1.
- Draft text logged: the diff adds no console call. Existing console calls (lines ~3409-3452, 868-1348) do not log draft text. PASS.
- Outbox survives switch: test 2 passes (failed-send bubble returns).
- Reload loses drafts: test 3 passes.

## Red-first / mutation (git archive copy in TMPDIR)
- Mutant: `const memoryStore = new Map();` (revert) -> test_0052_sensitive_mode_thread_switch tests 1 and 2 FAIL (draft empty, failed bubble missing). Tests are real red-first guards.
- Mutant: remove try/catch: not runnable (see above).

## Test runs (one file at a time)
- test_0052_sensitive_mode_thread_switch: 4 passed.
- test_0052_sensitive_mode_memory_only: 11 passed.
- test_0017_offline_outbox: 2 passed.
- test_0017_persist_drafts: first run 15 passed + 1 error; rerun 16 passed (flaky setup error, timing under load).
- test_0054_language_switcher: first run 1 failed (test_keyboard_only_switch_with_visible_focus[desktop]); rerun of that test passed (flaky). Not related to this change.

## Findings
- F1 (non-blocking): No test covers the cross-origin / no-parent fallback, which is a security property of the change. Add a test that frames the doc from a non-hub parent (or opens the doc alone and checks drafts still work and do not leak to localStorage). The alone case (`/<slug>/doc.html` direct) is also untested.
- F2 (non-blocking): No test that a draft typed in thread A is absent in thread B after a switch (isolation). Add one.
- F3 (non-blocking): index.html creates `window.sensitiveMemoryStore` even when SENSITIVE_MODE is false. Harmless (never written) but create it only when the mode is on.
- F4 (non-blocking, residual risk): The parent Map holds text for the whole index session, also after the thread is closed (selectDoc(null)) or the draft is no longer needed. It is memory only and lost on reload, so it matches the ADR, but state it in the ADR consequences.
- F5 (non-blocking): ADR 0052 amendment is marked Proposed in the bullet, correct (agents may not accept). But the ADR header still says "Accepted, Implemented ... including the sensitive-mode amendment" and architecture.md line 52 lists the new amendment without "Proposed". Readers cannot see that the new part is not accepted. Mark both.
- F6 (informational): Template version header says v92 while master is on another number; merge agent renumbers (as told).
