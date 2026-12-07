# Feature review 1 - sticky-thread-header-and-toc-scroll-spy (b8fbf16)

Verdict: CHANGES REQUESTED (3 small items; none block the acceptance criteria, but item 1 is a real user-facing trap).
Method: read the task file, PRD 4.2.15 and the diff 87cdfe7..b8fbf16 of `_template/doc.html`, tests, docs. Static review; I did not re-run the UI suite.

## Acceptance criteria
1. Slim sticky bar <= 56 px, title at every scroll/width: MET (`#thread-bar`, `--thread-bar-height: 3.5rem`, doc.html ~567; test per viewport).
2. Purpose line + current section: MET (`renderPurposeLine`, `updateScrollSpy`).
3. ToC highlight, within 200 ms: MET (rAF-throttled scroll listener, `toc-current`/`aria-current`; budget test exists).
4. Below 1280 contents reachable: MET (`#toc-select`, `xl:hidden`, synced with spy; test at 1024).
5. Breadcrumb thread > section: MET (`#thread-breadcrumb`).
6. Empty General/Artifacts collapsed, first real section within 400 px at 1280x720: MET (claimed ~380 px; tight margin, test covers it).
7. Compact comment box: MET (`rows="1"`, still `data-autogrow`). Compact was the right choice over "on demand": it keeps `data-compose-for` boxes always in the DOM, so persisted drafts (ADR 0052) and the outbox flow keep working. No conflict with an auto-grow task: `autoGrowCommentBox` still runs on input and after `restoreDrafts`.

## Findings (numbered)
1. Hidden drafts / hidden compose box in collapsed default sections. `restoreDrafts` (_template/doc.html:3584) fills a textarea inside a collapsed General/Artifacts `<details>` (set at :2262 `isUntouchedDefaultSection`, :2346 `applyCollapse`) without opening it. A user who typed a draft in General, reloaded after the thread got a real section, would not see it; the text sits invisible. Also the collapsed summary gives no hint that a comment box is inside. Request: in `restoreDrafts`, open the `<details>` (and set its stored collapse state to open) when a draft is restored into it; add a test. Optional: show a "Comment" hint in the collapsed summary.
2. "User who wants them back" is only half answered. Reopen paths that work: any comment, reply, item or tab (hash change in `applyCollapse` :2350 opens it), ToC click and `#toc-select` (`scrollToSection` :2941 opens it), the summary toggle (stored state then wins permanently). Gap: a thread with a real section and an untouched General has no obvious way to start a first comment except knowing to expand it. Acceptable, but document it in PRD 4.2.15 / ui-inventory ("click the General heading to open it") and keep the ToC entry for General visible (it is). No code change needed beyond item 1 unless the owner wants a per-thread opt-out.
3. Purpose line quality and duplication.
   a. `SHARED_NOTE_PURPOSE_MARKUP` (:3366) strips only leading markers. `**Goal:** ship X` gives `Goal:** ship X`; links `[a](b)` and trailing `**`/backticks stay as raw text. Strip inline markers too (or derive text from `htmlToText(renderMarkdown(line))`, which is already sanitized).
   b. The first line of a note is often a heading such as "# Notes" or "Shared note"; the bar then says nothing useful. The fallback is reasonable (see below), but prefer the first non-heading line when the first line is a heading.
   c. When the pinned note is collapsed, `pinnedNoteHtml` (:2016) shows the same first line (raw, markers kept) directly under the bar, so the purpose line and the pinned preview repeat the same sentence in two stacked bars, once cleaned and once raw. Request: make the collapsed pinned preview show different text, or hide the purpose line while the pinned note is visible and collapsed, or at least use one shared cleaning function. Decide with the product owner; it costs about 40 px of viewport for no new information.
   d. Proposal-only case: `pinnedNoteHtml` shows "(empty)" for an empty note with a pending proposal; fine, and the purpose line is then hidden as expected.

## Other checks (no change requested)
- Stacking: `#pinned-note` sticks at `--thread-bar-height` (z-20 under bar z-40); `--pinned-note-height` via ResizeObserver feeds `--sticky-clearance` used by `.section-wrap` and `.shared-note-section` scroll-margin and the spy line. Hidden note gives 0. Tests cover collapsed, expanded and absent note, with ToC-click landing. Good.
- Sanitizer: purpose line uses `textContent` (escaped); the `<img onerror>` test exists. Select options go through `escapeHtml`. No new raw `innerHTML` of user text.
- Persisted drafts: `restoreDrafts()` runs after render; textarea height handled. Only item 1 applies.
- Product-owner question framing: not a binary "first line vs purpose field". Suggested wording: "The sticky bar needs a one-line purpose. Today it uses the first non-empty line of the shared note (free, works for every existing thread, but depends on how the author starts the note). Do you want (A) to keep this, (B) to keep this plus a convention that the first line of every shared note is the purpose, stated in the agent instructions, or (C) a separate short `purpose` field (extra state, API and migration; threads without it still need the fallback)?" Recommendation: B now, C only if owners report notes that start with headings or long paragraphs. The first-line fallback is reasonable because it needs no schema change and degrades to hidden.
- Docs: CONTEXT.md, ui-inventory and prd are updated and consistent with behaviour. Template version bumped to 57 with changelog comment (v54/v57 comment order is odd but harmless).
