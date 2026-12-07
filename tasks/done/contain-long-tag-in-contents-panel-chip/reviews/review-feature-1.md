# Feature review 1 - contain-long-tag-in-contents-panel-chip

Verdict: APPROVED

- AC1 (200-char tag fully visible in contents panel at 1440 px): met. Chip wraps (break-all), `inner_text() == LONG_TAG`, chip edges inside `#toc-panel`. Test passes.
- AC2 (chip does not widen the panel): met. `#toc`, `#toc-panel`, page scrollWidth overflow <= 1 px. Test passes.
- XSS: tag text still passes through `escapeHtml(t)`. Unchanged.
- Test plan item covered by 2 UI tests. UI file: 6 passed. Non-UI suite: 361 passed.
- Mutation (archive copy): whitespace-nowrap restored -> the 2 new tests fail (plus 4 section-card tests, since the replace hit the shared pattern). Removing only `max-w-full` -> still 6 passed, so `max-w-full` is redundant and untested (non-blocking; `break-all` alone contains it).
- Docs: agents/ui-inventory.md 4.5 updated, matches code.
- Forbidden files: none in the diff. prioritized.csv untouched by both commits.
- ADR label: task has `adr: [0051]`, commit says `adr: none`. No repo rule in agents/*.md or CLAUDE.md found that requires otherwise. Non-blocking.
- Template version 82: v81 was current in the branch; fine (merge agent renumbers if needed).
