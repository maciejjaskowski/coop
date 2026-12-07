# Code review round 1: escape-titles-in-doc-list-and-archive

Commit 46e9377, diff vs upgrade. Verdict: APPROVED (no blocking findings; 3 non-blocking notes).

## Checklist (agents/REVIEW_CODE.md)
- Code comments: none added in index.html, archive.html or the test. OK.
- Magic constants: HTML_ESCAPES is a named table; the test uses named constants (RENDER_TIMEOUT_MS, SETTLE_MS, flags, selectors). OK.
- Docs in sync: ADR 0051 amendment and agents/ui-inventory.md sections 1 and 2 match the code. coop-api.md unchanged: no API change. architecture.md implementation flags: no ADR status change, ADR 0051 stays Accepted. OK.
- Private cross-file imports: none (standalone pages, test uses only conftest fixtures hub/page).
- Escape coverage: every interpolated title, slug, group, agent_id in text and attribute positions in index.html (card, group header, listener chip, data-* attrs) and archive.html is escaped; slug in href uses encodeURIComponent. Remaining unescaped interpolations are numbers or server-built strings (workStatusCounts, silentText, tag counts). OK.
- Test: two tests, hostile img/svg/script-in-title plus plain title with & and quotes; checks window flags, injected elements and visible text. Good, and the task records a fail-without-fix proof.

## Non-blocking notes
1. Duplication: escapeHtml now exists in 3 files (_template/doc.html:1066, index.html, archive.html). The author lists it as known; acceptable because pages are standalone. Suggest a follow-up task for one shared static script.
2. index.html:168 `frame.src = \`/${slug}/doc.html\`` and index.html:296 `prompt(\`...\"${group}\"\`)` do not use encodeURIComponent. Not exploitable (frame.src is not HTML; prompt is plain text; slugs are server-slugified), but inconsistent with the href now encoded in docCardHtml. Consider `encodeURIComponent(slug)` for consistency.
3. Group and agent_id escaping is not covered by a test (the task says groups are server-slugified, so defense in depth). Acceptable.
