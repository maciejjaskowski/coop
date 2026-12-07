---
ui_principle: No lost communication
adr: [0044]
findings: []
severity: medium
---

# Pi bridge prompt names the doc slug

## Problem
The prompt in `scripts/bridges/pi_rpc.py` (`_send_locked`, around lines 170-184) holds only `<section_id>..</section_id>` and the comment text. Pi does not know the doc slug, so it searches for it ("I don't have a doc slug").

Also, reply chunks are joined without a space or newline ("reference first.I posted").

Seen 2026-12-06 on hub 8123, group `pi-dev`, doc `pi-bridge-smoke-test`. The first replies took 85-90 s, against about 10 s before. The cause is not investigated.

## Acceptance criteria
- [x] The message sent to pi holds `<doc>{doc}</doc>` as well as the section id and the text.
- [x] Reply chunks are joined so that words do not run together (space or newline at the join).
- [x] The slow first reply (85-90 s) is investigated; the cause is written in the task notes, or a follow-up task is filed.

## Test plan
- Unit test for the bridge: the message passed to the `prompt` command contains `<doc>` with the slug.
- Unit test: two reply chunks "first." and "I posted" give text with a separator.
- Manual: run the pi bridge on hub 8123, comment on doc `pi-bridge-smoke-test`, check that pi does not ask for the slug and measure the reply time.

## Notes
- Keep `adr` in the front matter in line with the ADR that describes the pi bridge (0044, per the module docstring).

## Implementation
- `scripts/bridges/pi_rpc.py`: `_send_locked` now builds the message `<doc>{doc}</doc>\n<section_id>{section_id}</section_id>\n{text}`. `_collect_reply` joins text blocks with `REPLY_BLOCK_SEPARATOR` (`\n\n`) when another event (tool call, turn event) came between two text deltas. Deltas of one block stay joined as is, because they are sub-word pieces.
- `scripts/bridges/pi_skill_prompt.md`: tells pi that each message starts with `<doc>` and `<section_id>`.
- Tests (`scripts/bridges/test_pi_rpc.py`): doc slug in message; two blocks separated; deltas of one block not separated. Existing expectations updated. 46 bridge tests pass; full suite 297 passed, 1 skipped. Fail-without-fix: with the old `pi_rpc.py` swapped in, 5 tests fail.
- Front matter checked: `adr: [0044]` is right (ADR 0044 is the pi-rpc bridge). `ui_principle: No lost communication` is not defined in any principle list in the repo (no list exists); left as is.

### 85-90 s first reply (finding, no fix)
`~/interactive-docs-data/pi-bridge.log` holds only 3 comment cycles on 2026-12-06 (11:00-11:02): land to final reply took 10.7 s, 4.4 s, 11.5 s (the first one includes spawn of `pi`). No 85-90 s case is in the log, and `hub.log` is empty, so the cause cannot be found from existing data. The bridge logs no per-send duration and no pi event timing. Not reproduced.

### Open questions / limitations
- Separator rule assumes pi emits a non-text-delta record between two text blocks (verified only with a fake pi; the pi binary was not on PATH here, `text_start` event name unverified).
- Suggested follow-up: log send duration and time to first event in the daemon, then reproduce the slow reply on a throwaway hub.
- Manual test on hub 8123 not done (instructed not to touch it).

### Rework round 1
- ADR 0044 amended (2026-12-06): `<doc>` tag and reply-block join rule. Status unchanged.
- Message template is now `PROMPT_MESSAGE_TEMPLATE`; the block flag is `previous_event_was_text_delta`; no separator is added when a newline already sits at the join.
- Tests: weak tests removed; one parametrized test covers tool event, real `text_end`/`text_start`, no event, thinking between, and both newline cases.
- Known limitation: `text_end.content` (the authoritative block text) is ignored; deltas are concatenated as before.
- Follow-up filed: `tasks/todo/log-pi-bridge-send-timing.md` (timing logs, then reproduce the 85-90 s delay on a throwaway hub).

## Review
Round 1: feature APPROVED (non-blocking findings), code CHANGES REQUESTED. The code round 1 report never reached disk, so its findings are known only from the round 2 reports (real `text_end`/`text_start` test, weak tests, newline at join, docstring wrap, follow-up task). Round 2 (HEAD b23ee0a): feature APPROVED, code APPROVED. The UI reviewer was skipped: no UI files in the diff.
- Reports: `tasks/done/pi-bridge-prompt-names-doc-slug/reviews/` (`review-feature-1.md`, `review-feature-2.md`, `review-code-2.md`).
- Non-blocking: a whitespace-only first block still gets a separator (cosmetic); `text_end.content` ignored (documented in ADR 0044); separator and message template are code constants, not in `config.yaml`.
- Follow-up: `log-pi-bridge-send-timing` (stays queued in `tasks/prioritized.csv`) to find the cause of the 85-90 s first reply.
- Merged into `upgrade` after merging `upgrade` into the branch (only conflict: `tasks/prioritized.csv`, both sides kept). Backend after merge: 299 passed, 1 skipped.
