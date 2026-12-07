# Feature review, round 2: set-default-history-limit-200

Commits reviewed: f008d27 + db4c584 (branch task/set-default-history-limit-200).

## Verdict: APPROVED

## Checks
- Split documented honestly: the task file marks criterion 4 "MOVED to history-trimmed-note (follow-up task, not done here)" and the Implementation section says the ADR 0050 Consequences sentence "The history view says when versions were removed" is not true until the follow-up lands. ADR 0050 is not edited (human-accepted); OK.
- Follow-up `tasks/todo/history-trimmed-note.md` is complete: front matter, problem, 4 acceptance criteria (note at the limit, `max_entries` exposed in the version-list response, UI in `_template/doc.html`, coop-api.md), test plan (backend + UI with screenshots), notes. It is queued at the end of `tasks/prioritized.csv`; `set-default-history-limit-200` is removed from the queue.
- Code-review nits fixed: constants on top of the test file (DEFAULT_HISTORY_LIMIT, UNLIMITED, ENTRIES_OVER_LIMIT_*, HISTORY_AFTER_ONE_WRITE, ENV_OVERRIDE_LIMIT), named offsets, `monkeypatch.delenv` in the default test, new `test_env_override_beats_the_config_yaml_default`, module docstring updated.
- Criteria 1, 2, 3, 5 still met (see round 1). Only code change is `config.yaml` 0 to 200.

## Tests (run outside the sandbox)
- Full suite: `.venv/bin/python -m pytest -q -p no:tach` gives 305 passed, 1 skipped.
- Fail without fix: with `config.yaml` set back to 0, `tests/test_0050_history_and_version_search.py` gives 3 failed, 15 passed. Failing: default-from-config, one-over-limit drops oldest, overlong-stored cut on next write. Restored to 200 afterwards; tree clean except the untracked review dir.
- The env-override test passes with or without the fix by design (it checks precedence, not the default).

Written with the sandbox disabled; confirmed with `ls -l`.
