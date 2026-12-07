# Feature review, round 1: close-other-tag-editors-when-one-opens (commit bd77004)

Verdict: APPROVED

## Acceptance criteria
1. Opening a tag editor closes every other open one: met. `toggleTagEditor()` calls `closeOpenTagEditors(false)` only when the editor to open is hidden.
2. UI test opens two editors in turn, only one stays open: met. `tests/ui/test_0051_one_tag_editor_open.py` covers both orders.
3. Template version and changelog bumped: met (v97 header and history entry).

## Behaviour checks
- 2+ editors: the editor to open is hidden, so every open one closes first. Result: exactly one open.
- Toggle on an open editor (+tag, Cancel) is unchanged. It skips the close call and closes only itself.
- Escape closes all and returns focus to the +tag button (`closeOpenTagEditors(true)` untouched). Outside click still dismisses. `test_0051_tag_editor_dismiss.py`: 7 passed.
- Focus after the switch: the clicked +tag button keeps focus (`returnFocus` false). No focus jump to the old button.
- No stale state: all state is the `hidden` class. No new variables.

## Runs (UI run outside the sandbox, because local port binding is blocked there)
- New file: 2 passed, 3 skipped (screenshots, env-gated).
- `test_0051_tag_editor_dismiss.py`: 7 passed.
- `tests/test_template_version_tagging.py`: 4 passed.
- Red-first: mutation on a `git archive` copy (call removed) gave 2 failed. Worktree untouched.

## Non-blocking
1. Template v97 collides with the v97 on `upgrade`. The merge agent renumbers it (agreed).
2. `submitTags` calls `toggleTagEditor` after `render()`. The extra close call there is harmless.
