# Code review, round 1: expire-stale-sent-comments-in-outbox (commit faab2cf)

Checked against `agents/REVIEW_CODE.md`.

## Checks that pass
- No comments in the new Python, JS or test code. The v72 note inside the template header comment follows the existing version-tag convention (`tests/test_template_version_tagging.py`).
- ADR 0051 escaping: `data-pending-id="${escapeHtml(entry.id)}"`, handlers read `this.dataset.pendingId`; no id in an interpolated `onclick` string.
- 900 is in `config.yaml` (`outbox.sent_stale_after_seconds`), required field in `OutboxConfig`, env override works (test updated).
- Test file `tests/ui/test_0017_stale_sent_comment.py` is named by ADR number; docstring cites ADR 0017.
- ADR 0017 amendment is under "Status of this amendment: Proposed"; ADR header untouched.
- `agents/ui-inventory.md` Send status section updated. `agents/coop-api.md` speaks of "outbox timing values from config.yaml" without a key list: still in sync. `agents/architecture.md` lists `outbox` section generically: in sync.
- No dead code found in the diff. Backend 349 passed.

## Findings
1. (medium, no magic constants) `_template/doc.html`: `const STALE_CHECK_MARGIN_MS = 50;` is a hardcoded timing value. Move it to `config.yaml` `outbox` (with env override, model field, test) or remove the margin (for example re-render on the next poll tick or compute with `>=`).
2. (low, no magic constants) `const MS_PER_SECOND = 1000;` in the template. A unit conversion, but the rule says no hardcoded values. Either pass `sent_stale_after_ms` converted on the server, or name the config key `..._ms` like the sibling keys (`retry_base_ms`, `request_timeout_ms`) and drop the constant. The `_ms` suffix also matches the existing naming convention in this section.
3. (low, ubiquitous language) CONTEXT.md **Send status** lists only `sending`, `failed`, `sent`. The code now shows `data-send-status="stale"`. Add `stale` (a `sent` entry older than `outbox.sent_stale_after_seconds`) to the **Send status** entry.
4. (low, test) Test module has `WAIT_MS = 15000` and `SECTION_ID_ATTRIBUTE` constants: fine. `seed_sent_entry` uses a fixed `ts` string "2026-01-01T10:00:00Z": acceptable fixture data.

Verdict: CHANGES REQUESTED
