# Feature review, round 1: escape-titles-in-doc-list-and-archive

Commit reviewed: 46e9377. Verdict: **APPROVED**

## Acceptance criteria
- Titles escaped in index.html and archive.html: met. Only two pages list titles (`ls *.html`: archive.html, index.html; `_template/doc.html` escapes server-side per earlier task).
- Hostile `<img onerror>` / `<svg onload>` titles shown as text, no window flag: met by code (escapeHtml on every title) and by test assertions.
- Normal titles with `&` and quotes render as before: met; test PLAIN_TITLE covers `&`, quotes, `<b>`, `&amp;`.

## Interpolation audit (index.html, archive.html)
All remaining `${}` in innerHTML templates: title, slug (text, data-attr, href via encodeURIComponent), group, agent_id (text and attrs) are escaped. Unescaped ones are numbers/constants (counts, TAG_LABELS, TAG_CLS, silentText numeric output, isSelected class, unreadDot constant). Both sides of the `l.silent ? ... : l.agent_id` text are escaped as one string. No gaps found.

## Tests
- tests/ui/test_0051_titles_in_doc_list_and_archive.py: two tests (list, archive) check three window flags, absence of injected img/svg/script/b/[onerror]/[onload], and that visible title text equals the title. Real behaviour, strong assertions. Selector TITLE_SELECTOR `span.font-semibold` fits the fixed markup.
- Fail-without-fix: task file reports a swap-back proof (both fail on old HTML); the diff confirms old code interpolated raw `${d.title}`, so tests would fail. I could not re-run: Playwright is not installed in this worktree venv (`importorskip` skipped). Not a defect in the change.

## Non-blocking notes
- index.html:168 `frame.src = \`/${slug}/doc.html\`` is not encoded. It is a DOM property, not HTML injection, and slugs come from the server (slugified); optional hardening with encodeURIComponent.
- escapeHtml is duplicated in two pages (acknowledged in task).
- Group and agent_id escaping has no test (acknowledged; defense in depth).
