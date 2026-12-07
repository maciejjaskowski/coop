# Feature review 1: docs-and-guards (b08b60e..bf9d11b)

Verdict: APPROVED

UI review: N/A (no markup change).

## Checks run
- Backend `-p no:tach --ignore=tests/ui`: 648 passed.
- `scripts`: 2 failed (the 2 known stale-CSV tests in test_gen_prioritized_csv.py), 170 passed.
- `scripts/bridges`: 117 passed. `tach check`: OK.
- `scripts/ui_review_env.sh run tests/ui/test_ui_config_scroll_delays.py`: 2 passed.
- Mutations (git archive copy, each twice, all caught): v41 head moved into prose ("see v41") -> 1 failed; v41 preceded by a line without a period -> 1 failed; wrap message without file / without prefix / back to StopIteration -> 1 failed each; env override skipped for each of the 13 ui keys -> 1 failed each; scroll save delay hardcoded 200 -> 1 failed; scroll restore delay hardcoded 600 -> 1 failed.

## Per task
1. call-resolved-data-dir-once: met. One local `data_dir`, used in both places. Pure refactor.
2. favicon limit: met. ui-inventory.md and architecture.md both name `archive`, `index.html`, `doc.html`. Accurate against `PAGE_FILE_SUFFIX` in index.html (`/team/archive/` -> prefix `/team`, so `/team/favicon.ico`; `/api/...` fetches break too).
3. ADR 0052 status: met. No ADR set to Accepted by the agent. Same phrase in ADR header and architecture entry 52; comma splice fixed.
4. inventory line + tests: met. Line names doc page (v110), index and archive separately, and matches the code (`index.html` uses `UI_CONFIG.scroll_*`). Env test now covers all 13 keys. UI test checks both scroll delays come from config.
5. changelog v40/v41: met. Wording matches commits e039d84 (try/catch in enter and update callbacks, "section render failed" log) and 367174a (open/close count of script, style, textarea, title; fallback to escapeHtml). Template version number unchanged (comment-only). Floor lowered 42 -> 40.
6. changelog test: met. Counts only real entry lines.
7. wrap prefix: met. Message names prefix and file.
8. wrap-limit doc: met. Names both constants and file, rationale matches the done task.

## Findings (none blocking)
1. low: ADR 0052 header now reads "Accepted, Implemented, except the Thread switch amendment (Proposed) (accepted by the product owner, 2026-12-06), including the sensitive-mode amendment. The Thread switch amendment ... is Proposed ..." The second sentence repeats the new clause and two parentheses follow each other. Suggest dropping the repeated sentence or the first parenthesis.
2. low: the favicon regex also strips `archive.html` as last segment; docs list three prefixes only (implementer noted this). Optional: add `archive.html`.
3. low: `documented_versions` still counts a prose line `vNN lowercase...` that follows a line ending with a period (implementer stated this limit). Accepted trade-off.
4. low: dev-practices says "the owner may choose other numbers": speculation, can drop.
