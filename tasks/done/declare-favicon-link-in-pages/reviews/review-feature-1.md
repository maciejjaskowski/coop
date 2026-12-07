# Feature review 1 - declare-favicon-link-in-pages (commit 5427fa4)

Verdict: APPROVED

## Checks
- AC1 link tag in index.html, archive.html, _template/doc.html: met (exact tag, after charset meta).
- AC2 Chrome/Firefox/Safari tab icon: not testable headless. The tag is standard; the implementer says it is a manual check. Accepted.
- AC3 path prefix: the limit is documented in the v74 changelog and in ## Implementation. The task allows "or the limit is documented". Accepted. A relative href cannot work for both /index and /<slug>/doc.html.
- AC4 template version bumped 73 to 74 with changelog: met.
- Tests: tests/ui/test_favicon.py 6 passed (new 3 + old 3). tests/test_template_version_tagging.py 4 passed.
- Mutation on a git archive copy: removed the link in archive.html and broke the href in doc.html. 3 tests failed (archive link, doc link, doc page load). The tests catch both.

## Findings
1. (info, for orchestrator) `upgrade` is now at template version 75 (merge-base ba301b1, upgrade ad561c1). This branch has 74. On merge, the version line and changelog in _template/doc.html will conflict. Re-bump to 76 and keep the v75 entry. The implementer must merge `upgrade` first, per plan.md.
2. (low, optional) The v74 changelog entry says "documented"; no separate doc exists. This is fine for the task.
