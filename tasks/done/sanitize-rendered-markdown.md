---
ui_principle: Safe rendering
adr: [adr/0051-sanitize-rendered-markdown.md]
findings: []
severity: high
---

# Sanitize rendered markdown and old version previews

## Problem
A `<script>` in an agent reply or in a UI comment runs in the page. `renderMarkdown` (marked) output goes to `innerHTML` with no sanitizing. The history UI reviewer proved it: `window.__pwn3` and `window.__pwn4` were set. Inline handlers (for example `onerror`) in old version previews also run, because `scriptsAsText` handles only `<script>`.

## Evidence
- History UI reviewer of `history-and-version-search`: `window.__pwn3` (agent reply) and `window.__pwn4` (UI comment) were set.
- `scriptsAsText` removes only `<script>` elements in version previews.

## Acceptance criteria
- [x] All HTML from `renderMarkdown` and all version previews pass through an allow-list sanitizer (for example DOMPurify, or an equivalent) before `innerHTML`.
- [x] A `<script>` in an agent reply does not run.
- [x] A `<script>` in a UI comment does not run.
- [x] An inline handler (`onerror`, `onclick`) in a comment, a reply or a section version does not run.
- [x] Safe markup that users need (headings, lists, code, tables, links, line breaks) still renders as before.
- [x] A new ADR with status Proposed records the allow-list and the library choice.

## Test plan
- UI suite (`tests/ui`): Playwright adds a `<script>` and an `onerror` image to a comment, to a reply and to an old section version, then asserts that no window flag is set in any of them.
- UI suite: regression that normal markdown (bold, list, code, link) still renders.

## Notes
- HIGH PRIORITY. Do this task first.
- The library must be available offline (the hub page may have no internet access); decide in the ADR how to vendor it.

## Implementation
- ADR [0051](../../adr/0051-sanitize-rendered-markdown.md) (Proposed): DOMPurify 3.5.1, vendored at `_template/vendor/purify.min.js`, served by the `/_template` mount. Not a CDN: it is the security control and must work offline.
- `_template/doc.html` (version 54): `sanitizeHtml()` wraps `marked` output in `renderMarkdown()`; `scriptsAsText()` parses with `DOMParser`, turns `<script>` into text, then sanitizes. Section live `html` is unchanged (agent-owned, d3 charts).
- Tests: `tests/ui/test_0051_sanitized_markdown.py` (comment, reply, version, search result, normal markdown). The file has 8 tests (comment, reply, version, search result, live section html, DOM clobbering, `javascript:` link, normal markdown). With the sanitizer replaced by a no-op the hostile payloads fire (UI reviewer control run); enabled, all 8 pass.
- Screenshot: `tasks/done/sanitize-rendered-markdown/after-sanitized-thread.png`.
- Docs: `agents/ui-inventory.md`, `agents/architecture.md`, `CONTEXT.md` (Sanitizer).
- DOM clobbering: `SANITIZE_NAMED_PROPS` is on, with a UI test.
- A `[md](javascript:...)` link does not swallow the following text (UI test added, could not reproduce the loss).

### Follow-ups (out of scope)
- (a) Section tab title `${t.title}` is not escaped, and ids are interpolated into `onclick` strings (`_template/doc.html` around lines 1868, 1524, 3030).
- (b) `{{DOC_TITLE}}` is substituted raw into `<title>` and `<h1>` (`_template/doc.html` ~543/~574, `routes_docs.py` ~325); a title `<img onerror>` sent to `POST /api/docs` executes.

## Review

Merge commit: 42c5f4e (ADR [0051](../../adr/0051-sanitize-rendered-markdown.md), template version 54).

| Round | Feature | Code | UI |
|---|---|---|---|
| 1 | Approved (3 non-blocking notes) | Changes requested (report not saved; items listed in code round 2) | Approved (32 hostile payloads per surface, none fired; control run with a no-op sanitizer fired) |
| 2 | - | Approved | - |

Rework after code round 1: removed a prose comment block, added `Amends: 0050` to the ADR and architecture entry, added a "Rendered markdown" section to `agents/coop-api.md`, turned on `SANITIZE_NAMED_PROPS` (feature note 3) with a clobbering test, and added a test that pins "live section html still runs scripts" (tests 5 to 8).

Reports (`reviews/`): [feature 1](sanitize-rendered-markdown/reviews/review-feature-1.md), [code 2](sanitize-rendered-markdown/reviews/review-code-2.md), [UI 1](sanitize-rendered-markdown/reviews/review-ui-1.md). All three were recovered from agent transcripts, because the reviewers saved no files. The round 1 code report could not be recovered as a separate text (only round 2 had a final message). Screenshot: [after-sanitized-thread.png](sanitize-rendered-markdown/after-sanitized-thread.png).

### Follow-ups

- Section tab title and ids unescaped in `onclick` strings (todo: `escape-section-tab-title-and-ids`).
- `{{DOC_TITLE}}` unescaped in `<title>` and `<h1>` (todo: `escape-doc-title-in-page-head`).
- Missing header changelog entries v47-v54 in `doc.html` (todo: `add-missing-template-changelog-entries`).
- The vendored `purify.min.js` (sha256 `a13be6d8...476d64`) was not compared with the upstream release (sandbox blocked the CDN). Verify once with network access.
- Live section `html` still runs `<script>` on purpose (d3 charts); a direct user edit of section html stays trusted. ADR consequences say so.
- UI tests were not run by the feature and code reviewers (no Playwright in their venv); the UI reviewer ran them.
