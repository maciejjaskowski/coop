---
ui_principle: Fidelity
adr: []
findings: []
severity: low
---

# Check why struck-through text shows in a pi reply

## Problem
The owner saw struck-through text in an older pi reply block (comment 4742274d in doc `decisions`, 2026-12-06). `POST /api/reply` only appends, so no edit of the reply happened. The likely cause is markdown rendering: `~~text~~` or a `<del>` tag in the reply text. It was not reproduced in `investigate-duplicated-pi-reply-blocks`.

## Acceptance criteria
- [ ] The cause is reproduced first with a reply text, and written down in this file.
- [ ] If it is a rendering bug, a fix with a UI test; if the text contains `~~` on purpose, no code change and the finding is recorded.

## Test plan
- UI test: a reply with `~~x~~` (and one with `<del>x</del>`) renders as the owner expects, at 1440 and 375 px.

## Implementation
No code change. Finding: the strikethrough comes from the reply text, not from a rendering bug.

Reproduction (temporary UI test, real Chrome, deleted afterwards): each text was stored as reply `r1` in `state.json`, and the doc page was loaded.

| Reply text | Rendered `.reply-body` |
|---|---|
| `a ~~x~~ b` | `<p>a <del>x</del> b</p>` (struck through) |
| `a <del>x</del> b` | `<p>a <del>x</del> b</p>` (struck through; DOMPurify allows `<del>`) |
| `takes ~5 min and ~10 min total` | no `<del>` |
| `cost ~$5 to ~$10` | no `<del>` |
| `path ~/a and ~/b` | no `<del>` |
| `~~~` fenced block | `<pre><code>`, no `<del>` |

Cause: marked (GFM) turns `~~text~~` into `<del>`, and the sanitizer keeps `<del>`. Single tildes (approximations, paths, prices) do not trigger it. So the owner's struck-through text means the reply text itself contained `~~...~~` or `<del>` (agent wrote it on purpose, for example to mark a retracted statement). This is standard GFM behaviour, so no fix.

Tests run: the temporary repro above (passed, removed). No template, test or doc change, so no version bump, no backend suite run, no screenshots.

Open questions: to confirm for comment 4742274d in doc `decisions`, check its stored reply text for `~~` or `<del>`. The data was not reachable from this worktree. If the owner does not want GFM strikethrough in replies, a follow-up task could disable the `del` tokenizer in marked and forbid `<del>` in `SANITIZE_CONFIG` (this would also affect comments and version diffs, which use `<del>` deliberately).

## Review
Round 1 (commit 197e5a6): feature APPROVED, code N/A (no code change), UI N/A. Reports in `tasks/done/check-struck-through-text-in-pi-reply-rendering/reviews/`.
Evidence: the reviewer reproduced the cause independently in real Chrome at 1440 and 375 px: `~~x~~` becomes `<del>x</del>` (marked GFM), DOMPurify keeps `<del>`, and the browser draws a line-through. Single tildes (`~5 min`, `~$5`, `~/a`) give no `<del>`. This is not a rendering bug, so no code changed.
Honest limit: the cause is reproduced, but it does NOT explain the owner's case. The reviewer checked the stored data read-only: the owner's comment contains neither `~~` nor `<del>`, only single tildes. So the strike-through the owner saw is unexplained (maybe a different reply, an older template, or text changed since). No owner data is copied here.
Follow-up filed: `ask-owner-for-struck-through-reply-evidence` (ask the owner for a screenshot or the exact reply).
