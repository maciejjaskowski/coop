# Feature review 1: validate-tag-request-id-format-on-the-hub (c5bfe9d)

Verdict: APPROVED

## Criteria
1. Only an id matching `storage.COMMENT_ID_PATTERN` is accepted; non-string refused: met. `is_valid_comment_id` checks `isinstance(str)` then `fullmatch`.
2. Bad id gets 400, nothing stored: met. The check runs before `comments_file.open("a")`. Tests assert 400, body `{"error":"bad comment id"}`, and an empty comments file.
3. `agents/coop-api.md` states the format: met (Tags section).

## Edge cases checked
- non-string (int, float, bool, list, object): 400, no 422 (`id: Any`). `True`/`False` refused (isinstance str).
- empty string: 400 (behaviour change, see 1).
- CR, LF, trailing newline ("abc\n"): 400 (`fullmatch`, not `match`/`$`).
- 65 chars: 400. 64 chars: kept.
- null or omitted: generated hex id, valid format.
- Order: bad doc slug 400 still comes first; fine.

## Callers
- Browser `submitTags()` (`_template/doc.html:2614`) sends `crypto.randomUUID()` or `"t"+Date.now()+hex`. Both match the pattern (about 25 chars). No break. The fetch ignores the response, so a 400 would leave the optimistic tag pending; only a hand-made client can hit that. Not a regression.
- `tags_request_id` / `purgeConfirmedTags` uses the same id; valid ids unchanged.
- Daemon/bridge (`scripts/bridges/daemon.py`): tag_request lines are skipped, `since_id = line["id"]`; the id is now always safe there. No break.
- No other in-repo poster of `/api/tags` (grep).

## Empty-id refusal
Acceptable. Before, `""` fell to a generated id via `or`. No in-repo client sends `""`. Behaviour is consistent with `/api/comment`. Docs say it: coop-api.md ("including an empty one") and the task Implementation section.

## Findings
None blocking.
- (nit, optional) Task file says "12 failed before the fix"; my mutation check (route check weakened, on a `git archive` copy in $TMPDIR) gave 10 failed / 8 passed, as expected for a partial mutation. The tests do bite.

## Evidence
- `.venv/bin/python -m pytest -q -p no:tach --ignore=tests/ui`: 425 passed.
- Worktree not mutated.
