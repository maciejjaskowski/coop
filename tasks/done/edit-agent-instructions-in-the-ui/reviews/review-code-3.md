# Code review 3: edit-agent-instructions-in-the-ui

Commit 77634a2 (merge of upgrade c716e12; template v104), against agents/REVIEW_CODE.md. Verdict: **APPROVED** (one nit).

## Round 2 items
- Should 1 (ui-inventory 18b): FIXED. Section 18b now says that the name, text and hook fields get `maxlength` from `limits` (only when the limit is a number), that `#instr-new` is disabled at `max_variants`, and that `#instr-limit-hint` (`instructions.limit_reached`) gives the reason.
- Nit 1 (maxlength guard without `limits`): FIXED. `instructionLimitAttribute(limitKey)` sets `maxlength` only when `Number.isInteger(limit)`; `agentInstructions.limits` defaults to `{}` and `body.limits || {}`. `instructionVariantLimitReached()` is false when `max_variants` is missing. Test: `test_0056_fields_have_no_maxlength_when_the_hub_sends_no_limits`.
- Nit 2 (reason for disabled New variant): FIXED. `#instr-limit-hint`, en + pl, tests `test_0056_new_variant_is_disabled_at_the_variant_limit` and `test_0056_limit_hint_is_translated`.

## Merge resolution
- `_template/doc.html`: I compared the merge with both parents line by line. Every line of upgrade c716e12 is in the merge except the v103 header line and the end of the v103 comment (replaced by the v104 text); the v103 history entry stays above v104. Every line of e853970 that is missing is a string that v102/v103 moved to the catalog or changed (send status labels, version labels, time strings), not an instructions line. No conflict markers.
- `scripts/bridges/daemon.py`: `send(...)` now passes `prefix + text` and `post_thinking=functools.partial(self._post_thinking, doc, section_id)`. `_post_thinking` and the upgrade docstring (thinking before pi's own reply) are kept. Slash comments get `("", None)`, so they stay verbatim. `instructions_signature_sent` is set after a send that returned, and cleared on crash and on restart. The `posted_own_reply` thinking branch is the same as upgrade. Nothing lost on either side.
- Bridge tests: 102 passed (`scripts/bridges`), including the ADR 0047 thinking tests and the six `test_0056_` daemon tests.

## Checks
- Catalog keys: every `t("instructions.*")` key is a literal and exists exactly twice (en and pl).
- Comments: no new Python comments. The only added comment is the v104 template history entry (the file's convention). No new magic constants; limits stay in `config.yaml`.
- Test names: `test_0056_` (endpoint, daemon, UI). Merged upgrade tests keep their own names.
- Test runs: `tests --ignore=tests/ui` 467 passed, 7 failed, all in `tests/test_token_usage.py` (not touched by this task; they need the network, which my sandbox refuses). `scripts` 137 passed, 1 failed: `test_ui_review_env.py::test_free_port_prints_a_bindable_port` (sandbox blocks the bind; not touched by this task). `scripts/bridges` 102 passed. UI file: 25 passed (sandbox off).

## Mutation (clean `git archive` copy under $TMPDIR, `sed -i ''`, grep confirmed `return {};` in `instructionLimitAttribute`)
- Removed the `maxlength` assignment: the UI file gave **1 failed, 24 passed**. The failing test is `test_0056_fields_carry_the_size_limits_from_config` (`None == '100'`). No timeout and no other failure, so the mutation is isolated and the test guards the behaviour.
- The "extra timeout" in `..._no_limits` does not reproduce. That test is robust: it routes `GET /api/agent-instructions?*` and drops `limits`. If the route did not match, the real `maxlength` would be present and the test would fail, so it cannot pass by accident. It also fails if the code writes `String(undefined)`. Under this mutation it passes (correctly: no attribute either way); it does not mask the first test.

## Must
None.

## Should
None.

## Nit
1. `scripts/bridges/daemon.py`: the blank line between `_instructions_prefix` (`return block, signature`) and `def _post_thinking` is missing (merge artifact). Add one blank line.
