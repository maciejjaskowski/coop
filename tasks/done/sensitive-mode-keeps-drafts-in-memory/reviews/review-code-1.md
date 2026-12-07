# Code review round 1: sensitive-mode-keeps-drafts-in-memory (commit 95e3a6c)

Verdict: APPROVED

Runs: `.venv/bin/python -m pytest -q -p no:tach` = 306 passed, 1 skipped. New UI file alone = 4 passed.

## Checked, no blocking finding
- Template v61: readStoredJson/writeStoredJson are the only localStorage users for Drafts and Outbox; switch is the existing SENSITIVE_MODE. Purge runs at load before the Outbox restore (line ~4055), so nothing is restored. Header number and changelog in sync; version tagging test passes.
- Docs: agents/ui-inventory.md updated. coop-api.md not affected (no API change). architecture.md flags unchanged. CONTEXT.md terms (Draft, Outbox, Sensitive mode) used.
- No code comments added. Storage keys in tests come from storage.DRAFTS / storage.OUTBOX config, not duplicated literals.
- Fixture sensitive_mode_off uses monkeypatch.setattr, so storage.SENSITIVE is restored after each test. The hub runs in-process and the route reads storage.SENSITIVE per request, so the flip works. No leak to other tests. Test 3 flips twice with monkeypatch inside one test; also restored.
- Task file, prioritized.csv (task removed), file names (test_0052_...) match ADR 0052.

## Non-blocking suggestions
1. Duplication: COMMENT_BOX, VISIBLE_COMMENT_BOX, SEND_BUTTON, FAILED selectors and SAVE_WAIT_MS are copied in the new file and in test_0017_*.py. Move to tests/ui/conftest.py or a shared helper module when next touched. (SEND_BUTTON is unused in the new file; remove it.)
2. test_mode_on_by_default asserts `storage.SENSITIVE is True`. It fails if the developer shell exports INTERACTIVE_DOCS_SENSITIVE=0. Consider monkeypatching to True explicitly in that test.
3. purgeStoredPersistence: the catch block has `return` only; an empty-effect swallow. Acceptable, but a name like "ignore storage errors" in the log is not needed; leave as is.
4. Fixture is applied per file via pytestmark; a new test that needs persistence must remember it. Accepted.
