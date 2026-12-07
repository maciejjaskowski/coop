# Code review 1: edit-agent-instructions-in-the-ui

Commit 137bbb5, checked against agents/REVIEW_CODE.md and ADR 0051. Verdict: **CHANGES REQUESTED** (one must: size cap).

## Must
1. No size cap on instruction input. `PutAgentInstructionsRequest` accepts any number of variants and any length of name, text and hook text. Every changed PUT also writes a control line with a `shared_note` snapshot to the append-only `comments.jsonl`, and the endpoint is not owner-only until ADR 0057 lands. One large or repeated PUT grows the data and the agent's read without bound. The bridge also copies the whole text into every changed prompt. Add limits in `config.yaml` with env override (max variants, max name length, max text length, max hook text length). Validate them in the pydantic request model, answer 400 or 413 with a clear error, and add `test_0056_` tests for each limit. Mirror the limit as `maxlength` on the UI fields. Precedent: `SLUG.max_length` in storage.py is config-backed. The 50MB literal in routes_attachments.py is not a model to copy.

## Should
1. Hardcoded values: the file name `"agent_instructions.json"`, `indent=2` in `save`, and `HOOK_EVENTS` are module literals. Named constants are acceptable for the file name and hook list (format identifiers, like `notes.json`). The limits from Must 1 must go to config.yaml. The daemon templates (`INSTRUCTIONS_BLOCK_TEMPLATE` and two more) are named; fine.
2. Docstring as comment: the `save` docstring ("Writes the variants; appends one control line...") explains what the code does. Rename `save` to `save_and_report_change`, or split into `store_variants` and `announce_change`, then delete the docstring. Module docstrings follow the repo convention (notes.py, routes_*.py); keep them but do not grow them. No `#` comments were added in Python. The HTML v101 version comment is required by the template rule.
3. Naming: `instructions_sent` in `_DocState` holds a signature, not the sent text. Rename to `instructions_signature_sent`. Add **Hook** (one of before_reply, on_comment, on_stop) to CONTEXT.md, since the word is now a domain term in UI, API and bridge. **Agent instructions** is already added.
4. `tach.toml`: `agent_instructions` declares a dependency on `interactive_docs.models` and imports nothing from it. Remove it.
5. Docs sync: agents/coop-api.md omits the 404 and doc 400 errors (see feature review Should 3). agents/architecture.md already lists ADR 0056 as Accepted and this task adds no implementation flag, so it is in sync. The `app.py` docstring line that lists route modules is now far longer than its neighbours; re-wrap.

## Nit
1. `_checked_doc` returns `JSONResponse | None` and the PUT re-checks `body.doc is None` only for the type checker. Required `doc` and `variants` fields in the request model would drop two branches (FastAPI answers 422). Optional.
2. `INSTRUCTIONS_HOOK_LABELS` maps each event to `{labelKey: ...}`; a plain string is enough.
3. `has_valid_active_count` and `has_unique_ids` could be one `invalid_reason` function so the route has one refusal path.
4. The hostile-input UI test covers the name only. Put markup into text and a hook too, to cover the diff `innerHTML` path.

## Checks that passed
- Private cross-module imports: none. The route imports the `agent_instructions` module; the module uses only public `storage` names (`doc_dir`, `write_lock`, `comments_file`, `now_iso`, `template_version`, `shared_note_snapshot`). tach layout mirrors notes.
- XSS (ADR 0051): all variable text goes through `textContent` or `setAttribute` in `instrElement`. The only `innerHTML` is the diff box. Its input goes through `sharedNoteDiffHtml` -> `diffRunsHtml` -> `escapeHtml`, and the legend uses `tHtml` on catalog keys. Variant ids are used only in `getElementById` and attributes, not in selectors. Pass.
- Test names: all new tests and files use `test_0056_`, matching ADR 0056, including the bridge tests. Pass.
- ADR 0021 tolerance: invalid variant, corrupt file and two-active-on-disk are handled and tested.
- comments.jsonl stays append-only: tested.
