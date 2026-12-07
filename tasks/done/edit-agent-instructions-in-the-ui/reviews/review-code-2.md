# Code review 2: edit-agent-instructions-in-the-ui

Commit e853970, against agents/REVIEW_CODE.md. Verdict: **CHANGES REQUESTED** (one should-level doc gap, no must).

## Round 1 items
- Must 1 size caps: FIXED. `config.yaml` `agent_instructions` section, `storage.AgentInstructionsConfig` (all `ge=1`), `storage.AGENT_INSTRUCTIONS`, env override `INTERACTIVE_DOCS_AGENT_INSTRUCTIONS_<KEY>` (tested). `PutAgentInstructionsRequest` model validator answers 400. `maxlength` on name, text and hooks; "New variant" disabled at the limit. `test_0056_` tests for each limit.
- Should 1 hardcoded: format constants kept (file name, hook list); limits in config. OK.
- Should 2 docstring: FIXED (`save_and_report_change`, docstring removed). No new `#` comments in Python. The HTML template history block is the only comment added.
- Should 3 naming: FIXED (`instructions_signature_sent`; **Hook** in CONTEXT.md with _Avoid_).
- Should 4 tach: FIXED (`models` dependency removed).
- Should 5 docs: coop-api.md FIXED (limits, errors, not-enforced note, slash rule). `app.py` docstring re-wrapped.
- Feature should (slash command): FIXED, see feature review 2.

## Mutation checks (git archive copy)
- Remove text-length check: `test_0056_too_long_text_is_refused` and `test_0056_refused_save_writes_no_control_line` fail.
- Remove variant-count check: `test_0056_too_many_variants_are_refused` fails.
- Remove hook-length check: `test_0056_too_long_hook_text_is_refused` fails.
- Name-length check not mutated; its test checks limit and limit+1.
- Remove `maxlength` from the text field in the template: the UI file on the copy gave 23 failed of 23, so the copy was broken by the environment, not by the mutation. INCONCLUSIVE. `test_0056_fields_carry_the_size_limits_from_config` reads the attribute on name, text and hook, so it guards the UI, but I did not prove it by mutation.

## Other checks
- Private cross-module imports: none.
- XSS: `maxlength` set through `setAttribute`; variant text through `textContent`. Hostile name, text and hook show as text (UI review 1).
- Test names: all `test_0056_`.
- architecture.md: ADR 0056 already Accepted, no implementation flag to change. In sync.
- Cap values live only in config.yaml. No new literals in code.

## Must
None.

## Should
1. `agents/ui-inventory.md` section 18b is not updated. It does not say that fields carry `maxlength` from `limits` in the GET answer, and that `#instr-new` is disabled at `max_variants`. Add two lines.

## Nit
1. `String(agentInstructions.limits.max_name_length)` gives "undefined" if a hub answers without `limits` (older hub). Browsers ignore the bad attribute, so it is harmless; set it only when the limit is a number.
2. Round 1 nits (required request fields, label map, one `invalid_reason`, `indent=2` literal) remain; optional.
