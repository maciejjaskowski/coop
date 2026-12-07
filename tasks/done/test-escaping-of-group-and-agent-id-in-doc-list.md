---
ui_principle: Safe rendering
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: low
---

# Test escaping of group and agent id in the doc list

## Problem
Follow-up from the reviews of `escape-titles-in-doc-list-and-archive`. `index.html` escapes group and agent id, but no test proves it. The server slugifies groups, so this is defense in depth.

## Acceptance criteria
- [x] A test feeds a hostile group name and agent id to the doc list (for example by stubbing the API response).
- [x] The test asserts no window flag, no injected elements, and that the visible text equals the value.

## Test plan
- UI suite: route the list API with hostile group and agent id values; assert no flag and literal text. Prove it fails without the escaping.

## Implementation

### Changes
- No production change. `index.html` already escapes group and agent id; the test pins it.

### Tests
- `tests/ui/test_0051_group_and_agent_id_in_doc_list.py::test_doc_list_shows_hostile_group_and_agent_id_as_text` routes `/api/docs` and `/api/groups` with a hostile group (`<img onerror>` plus `"><b>`) and two hostile listener agent ids (`<svg onload>`, `"><script>`).
- Asserts: no window flag, no injected element in `#list`, the group heading text equals the group, `data-group` equals the group, each listener `data-agent` and visible text equals the agent id.
- Run: 1 passed.

### Mutation evidence (git-archive temp copy, escaping removed one place at a time)
| Mutation | Result |
|---|---|
| group `<h2>` unescaped | fails: `__pwn_group_img` flag set |
| `data-group` unescaped | fails: injected elements count 2 |
| listener visible text unescaped | fails: injected elements count 2 |
| listener span `data-agent` unescaped | fails: injected elements count 1 |
| clear-button `data-agent` unescaped | fails: injected elements count 1 |

## Review
Round 1 (commit 28adc29): feature APPROVED, code APPROVED, UI N/A (test-only). No findings. Reports in `tasks/done/test-escaping-of-group-and-agent-id-in-doc-list/reviews/`.
Evidence: `tests/ui/test_0051_group_and_agent_id_in_doc_list.py` 1 passed; two mutations in a git-archive copy (unescaped group in `<h2>`, unescaped `data-agent` in the listener) each make it fail.
Merge: template not touched (stays v77).
Follow-ups: none.
