# Code review 1: keep-drafts-across-thread-switch-in-sensitive-mode (commit 779ff0e), per agents/REVIEW_CODE.md

Verdict: APPROVED (non-blocking findings only)

Checklist
1. Code comments: none added in index.html, doc.html JS, or the test. The v92 entry is in the template version history (allowed). PASS.
2. Magic constants: the property name is a named const SENSITIVE_MEMORY_STORE_NAME. PASS, but see C1 (duplicated in two files). Test constants are named; `+ 200` ms in the draft debounce wait is a literal (C3).
3. agents/coop-api.md: no API change; in sync. PASS.
4. architecture.md implementation flags: line 52 updated; does not show the amendment as Proposed (C2).
5. Test names vs ADR: file test_0052_sensitive_mode_thread_switch.py matches ADR 0052. PASS.
6. XSS: no HTML is built. The tooltip is set through the existing title attribute path from the catalog; no new innerHTML. The Map holds JSON strings only. PASS.
7. ADR amendment: bullet says "Proposed"; the ADR was not accepted by an agent. PASS (header wording: C2).
8. Docs: ui-inventory.md updated; the edited bullet is one very long line that mixes mechanism and tooltip text (C4). No remaining "thread switch loses" text in docs/catalogs (grep).

Findings
- C1 (non-blocking): the string "sensitiveMemoryStore" is declared as a const in both index.html and _template/doc.html. A rename in one place silently breaks sharing; the tests would catch it. Consider one shared source (for example the existing /_template/ shared script, as escape-html.js is) or accept and note in ui-inventory.
- C2 (non-blocking): mark Proposed in the ADR header status and in architecture.md line 52 (see feature F5).
- C3 (non-blocking): `storage.DRAFTS.save_debounce_ms + 200` and RENDER_TIMEOUT_MS are literals in the test; name the 200 ms slack.
- C4 (non-blocking): ui-inventory bullet is hard to read; split into two bullets.
- C5 (non-blocking): the test helper open_split_pane takes `second_slug` but never uses it. Remove the parameter.
- C6 (non-blocking): parentMemoryStore() returns `shared` after only a duck-type check on `.get`; also check `.set` since memoryStore.set is called.
- C7 (informational): tests are flaky under load (test_0017_persist_drafts setup error and test_0054 keyboard test failed once, passed on rerun); unrelated to this diff.
