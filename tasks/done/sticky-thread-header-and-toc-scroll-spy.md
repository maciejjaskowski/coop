---
ui_principle: [At first glance, View Utilization]
adr: none
findings: [A-03, A-04, A-05, A-06]
severity: high
---

# Sticky thread header, purpose line and scroll-following contents

## Problem
After scrolling, the user cannot tell which thread this is, what it is about, or which section they are in. The title is only in the browser tab. The contents list does not follow the scroll, and below 1280 wide there is no contents list at all. The first ~900 px of the page are spent on header, Add box and an empty General/Artifacts pair before any real section shows.

## Evidence
- A-03: tasks/review_ui/screenshots/a-top-1280x720.png, tasks/review_ui/screenshots/a-scroll30-1280x720.png
- A-04: tasks/review_ui/screenshots/a-scroll60-1920x1080.png, tasks/review_ui/screenshots/a-scroll30-1024x700.png, tasks/review_ui/screenshots/a-scroll30-1280x720.png
- A-05: tasks/review_ui/screenshots/a-top-1920x1080.png, tasks/review_ui/screenshots/a-scroll60-1920x1080.png
- A-06: tasks/review_ui/screenshots/a-scroll60-1920x1080.png, tasks/review_ui/screenshots/a-scroll30-1024x700.png, tasks/review_ui/screenshots/a-scroll30-1280x720.png

## Acceptance criteria
- [x] A slim sticky header (at most 56 px high) shows the thread title at every scroll position and every width from 1024 up.
- [x] The header shows a one-line purpose or summary (from the shared note) and the current section name.
- [x] The current section is highlighted in the contents list (scroll-spy) and updates within 200 ms of scrolling.
- [x] Below 1280 wide, the contents are reachable (for example a dropdown in the sticky header).
- [x] The header shows a breadcrumb for the current position (thread > section). Nested items are gone after remove-leftover-subthread-ui, so one level is enough.
- [x] Empty default sections (General, Artifacts) are collapsed, and the first real section starts within the first 400 px at 1280x720.
- [x] The comment box in each card is shown on demand or compact, so cards do not repeat a tall empty textarea.

## Test plan
- UI suite: Playwright scrolls to 30% and 60%, asserts the header text equals the thread title, the current section name matches the section in view, and the contents highlight matches.
- UI suite: at 1024 wide, assert the contents control exists.
- Screenshot proof at the four widths used in the review.

## Notes
- If the shared note is empty there is no purpose line. Decision for the product owner: use a first-line fallback, or ask the agent to fill a short "purpose" field.
- Design together with contents-panel-overlap and pin-shared-note-and-clearer-proposal-diff (the pinned note feeds the purpose line).

## Implementation
- Template version 57 (merged `upgrade` at ec56c10: sanitize 0051, drafts 0052, pinned note v56). `_template/doc.html` only; no backend change, no ADR (`adr: none`).
- `#thread-bar`: sticky, 56 px, full width. Title, purpose line, breadcrumb `title > current section`, and `#toc-select` (visible below `xl`, so below 1280 wide).
- Purpose line: first non-empty line of the shared note with markdown markers stripped. Empty note: line hidden. Decision for the product owner: no "purpose" field yet.
- Scroll-spy: `updateScrollSpy()` on scroll (one animation frame), resize and each `renderToc()`. It sets `toc-current` and `aria-current` on the ToC entry, the breadcrumb and `#toc-select`.
- `#toc-panel` sticks below the bar (CSS variable `--thread-bar-height`); `.section-wrap` has a matching `scroll-margin-top`. Collapse persistence (`coop.toc.collapsed`) is unchanged.
- Untouched `general`/`artifacts` sections start collapsed once the thread has a real section (a brand new thread keeps General open, so the owner still sees a comment box) (stored collapse state still wins; any change opens them). Collapsed cards and an empty shared note are compact. The header is one row, "Add" controls are one row. First real section starts at about 380 px at 1280x720.
- Stacked bars: `#pinned-note` sticks at `--thread-bar-height`, below the thread bar. `--pinned-note-height` (ResizeObserver, 0 when hidden) feeds `--sticky-clearance`, the `scroll-margin-top` of sections and the shared-note section, and the scroll-spy line. Empty pinned note: hidden, thread bar alone. The purpose line is set with `textContent`, so it is escaped (test with an `<img onerror>` note).
- Comment box starts at one row (still auto-grows). Chosen over "on demand" so the existing flows and tests keep working.
- Tests: `tests/ui/test_sticky_thread_header_and_toc_scroll_spy.py` (4 viewports, scroll 0/30/60 %, highlight, 200 ms budget, 1024 wide select, no overlap, collapse persisted, default sections, comment box).
- Screenshots: `tasks/done/sticky-thread-header-and-toc-scroll-spy/` (top, 30 %, 60 % at 1024x700, 1280x720, 1440x900, 1920x1080; `pinned-collapsed-toc-click` and `pinned-expanded-toc-click` at 1280x720). Regenerated after the final collapse rule and the merge.
- Docs: `CONTEXT.md` (Thread bar, Current section), `agents/ui-inventory.md` 4.5, `agents/prd.md` 4.2.15.
- Review 1 fixes: `html` `scroll-padding-top: var(--sticky-clearance)` replaces the per-section scroll-margin (focus and jumps stay below both bars; Tab sweep tests at 1280 and 375). At the page bottom the lowest section is current. `restoreDrafts()` opens a collapsed default section; its summary shows "Click to add a comment". Purpose line: `cleanMarkdownLine()`, first non-heading line, hidden while the collapsed pinned note repeats it. Scroll-spy skips work when the section is unchanged; resize shares the rAF throttle. The single console 404 is the browser's automatic `/favicon.ico` request (no favicon exists in master either); not changed.

## Review

Merge commit: 018ebe9 (no ADR; template version 57).

| Round | Feature | Code | UI |
|---|---|---|---|
| 1 (b8fbf16) | Changes requested (3 items) | Changes requested (10 items) | Changes requested (2 defects) |
| 2 (ad0a931) | Approved | Approved | Changes requested (1 defect) |
| 3 (124f16b) | - | Approved (code + UI re-review) | Approved |

Rework: hidden drafts in collapsed default sections (`restoreDrafts()` opens the section, summary says "Click to add a comment"); purpose line cleaned (inline markers, first non-heading line, hidden while the collapsed pinned note repeats it); the lost v55 changelog entry restored and ordered; named constants in tests; `html { scroll-padding-top: var(--sticky-clearance) }` so focus is not hidden behind the bars (WCAG 2.4.11); the lowest section becomes current at the page bottom; scroll-spy skips work when the section is unchanged; default sections stay collapsed across reloads (round 2 UI defect).

Reports (`reviews/`): [feature 1](sticky-thread-header-and-toc-scroll-spy/reviews/review-feature-1.md), [feature 2](sticky-thread-header-and-toc-scroll-spy/reviews/review-feature-2.md), [code 1](sticky-thread-header-and-toc-scroll-spy/reviews/review-code-1.md), [code 2](sticky-thread-header-and-toc-scroll-spy/reviews/review-code-2.md), [UI 1](sticky-thread-header-and-toc-scroll-spy/reviews/review-ui-1.md), [UI 2](sticky-thread-header-and-toc-scroll-spy/reviews/review-ui-2.md), [UI 3](sticky-thread-header-and-toc-scroll-spy/reviews/review-ui-3.md). Reviewer screenshots: `sticky-thread-header-and-toc-scroll-spy/reviews/ui1`, `ui2`, `ui3` (scripts not kept).

### Follow-ups

- Purpose line decision for the product owner (todo: `decide-thread-purpose-line-source`).
- `agents/ui-inventory.md` lines about default sections must say they stay collapsed on reload while the stored state is collapsed (todo: `fix-ui-inventory-default-section-reload-text`).
- Manually collapsed normal sections reopen after reload (pre-existing; folded into `collapse-controls-and-persisted-state`).
- No favicon served: `/favicon.ico` returns 404 on every page (todo: `serve-a-favicon`).
- Send button clipped at 375 px (pre-existing; see `fix-send-button-clipped-at-375`).
