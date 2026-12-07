# Feature review 2: disable-gfm-strikethrough-in-rendered-markdown (fd271ac)

Verdict: APPROVED

## Findings
1. U1 fixed. `MARKDOWN_INLINE_MARKER` no longer has `~~` (_template/doc.html:4378). `cleanMarkdownLine` is its only user (line 4438), used by the collapsed shared-note bar. Python re-simulation of old vs new regex on the test text: old gives `keep struck and ~single~`, new keeps `~~struck~~ and ~single~`. So the old regex makes `test_collapsed_note_bar_keeps_tildes` fail.
2. No other helper strips `~~`: `rg '~~'` over non-test, non-task files finds only the template history and ui-inventory. A lone `~~` stays literal everywhere now, consistent with the task.
3. T3 present: `test_tildes_inside_code_stay_code` checks no del/s/strike, inline code text `~~inline~~`, fenced block keeps `~~fenced~~`. Code renderer is untouched, so it holds.
4. Screenshot en-375 shows the collapsed bar `keep ~~struck~~ and ~single~` and the expanded reply with tildes.
5. LIMIT: I could not run the pytest UI tests or the real mutation run. Playwright is not importable in this worktree venv, `mktemp` in the sandbox TMPDIR was denied, and a broader search outside the sandbox was refused by the permission classifier. The mutation result is by regex simulation, not by test run. Author reports 10 passed. Please run once where Playwright exists.
