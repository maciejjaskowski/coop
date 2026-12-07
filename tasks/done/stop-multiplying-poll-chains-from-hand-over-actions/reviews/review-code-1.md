# Code review 1 - stop-multiplying-poll-chains

Verdict: APPROVED

REVIEW_CODE checks:
- Comments: the only new comment text is the v134 entry in the template history block (allowed). The test has only the module docstring, same style as other `test_0056_*` files. No code comments added.
- Magic constants: the test uses named constants. The poll interval in the template comes from `UI_CONFIG.poll_ms`.
- Docs in sync: `agents/ui-inventory.md` section 3 updated. `agents/coop-api.md` and `agents/architecture.md` flags: no API or flag change, nothing to update.
- Test name: `test_0056_hand_over_actions_keep_one_poll_chain.py` has the ADR number; the function is `test_adr_0056_...`.
- t() keys: none added or changed; `t("listeners.stop_failed", ...)` stays literal.
- Template version bumped 133 -> 134 with history note. Backend 667 passed, tach ok, UI test passes.

Findings (minor, not blocking):
1. Older history notes in `_template/doc.html` (near lines 878 and 893) say "poll() numbers every state request" and "poll() ignores a state response older than...". This now happens in `refreshState()`. History blocks describe past versions, so leaving them is fine.
2. Test constant `POLL_INTERVAL_MS = 2500` repeats `ui.poll_ms` from config. If the config default changes, the window changes silently. Optional: read it from the UI config.
