---
ui_principle: No surprises
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: low
---

# Keep single tildes in the old-marked del fallback

## Problem
The string-signature fallback of `mdRenderer.del` always writes double tildes, so `~x~` becomes `~~x~~` when an old marked version is loaded.

## Evidence
- [ ] With the old marked signature, `~x~` stays `~x~` and `~~x~~` stays `~~x~~`, or the loader pins marked so the fallback is not needed.

## Acceptance criteria
- Code review 2 and feature review 1 of disable-gfm-strikethrough-in-rendered-markdown (non-blocking).

## Test plan
- A test per acceptance criterion; each fails without the fix.

## Implementation
- `_template/doc.html` (v114): the marked script is pinned to `marked@15.0.12` (the version the unpinned URL served), so one marked version loads. The string-signature fallback of `mdRenderer.del` is removed; the token path keeps `~x~` as `~x~` and `~~x~~` as `~~x~~`. History entry added. `agents/ui-inventory.md` updated.
- `tests/ui/test_0051_strikethrough_disabled.py`: new `test_marked_is_pinned_to_one_version_so_no_old_signature_fallback_is_needed` (fails when the pin is reverted, checked twice on an archive copy) and `test_single_and_double_tildes_keep_their_own_delimiter`. 12 passed.
- No screenshots: no visible change.
- Rework round 1: removed the dead old-signature branch of `mdRenderer.code` (now token-only) and the stale "differs across marked versions" comment in `_template/doc.html`; `agents/ui-inventory.md` now says both `del` and `code` take only the token. No new test needed (existing code-block tests cover it).
- Limits: The pin means upgrading marked is now a deliberate change.

## Review
Round 1: feature APPROVED, code CHANGES REQUESTED (1 finding: stale "differs across marked versions" comment and dead old-signature branch of `mdRenderer.code` in `_template/doc.html`, plus a conflicting line in `agents/ui-inventory.md`), UI N/A (no visible change). Round 2 (commit 8445929): feature APPROVED, code APPROVED, no findings. Outcome: APPROVED.
Merge: `upgrade` merged into the branch; conflict only in the `_template/doc.html` version header and history block (branch v112 vs upgrade v112 and v113). Renumbered to v114 (header, history entry, `agents/ui-inventory.md`, task file). The `marked@15.0.12` pin and token-only `mdRenderer.del` and `mdRenderer.code` are kept.
Non-blocking notes: the claim that 15.0.12 is what the unpinned URL served cannot be checked from the repo. Upgrading marked is now a deliberate change.
