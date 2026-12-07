# UI review 1 - sticky-thread-header-and-toc-scroll-spy (commit b8fbf16)

Verdict: **CHANGES REQUESTED** (2 defects, 2 minor notes)

Method: Playwright with Chrome fallback against a throwaway hub (port 8201, own data dir, stopped by PID).
Docs: 9-section doc with 25-paragraph shared note; empty-note doc; hostile-note doc; short-tail doc.
Viewports: 1440x900, 1280x720, 1024x700, 768x900, 375x800.
Screenshots: `tasks/review/sticky-thread-header-and-toc-scroll-spy/ui1/` (uncommitted).
`-m ui` files, run one by one: all pass (offline_outbox 2, persist_drafts 15, sent_comment_rendering 0 selected, pinned_note 8, liveness 3, history_search 9, sanitized_markdown 8, auto_growing_comment_box 6, contents_panel_layout 6, sticky_thread_header 31).

## Changes requested

1. **Focus is hidden behind the sticky bars (WCAG 2.4.11 Focus Not Obscured) - no scroll-padding.**
   Tabbing from the search box into the first column reaches the column controls (`+`, `◂`, `M`, `×`), the General `summary`, and General `+tag`. Chrome scrolls them to viewport y 0-63.
   The thread bar covers 0-56 and the collapsed pinned note covers 56-96. `elementFromPoint` returns the bar or pinned note, so the focused control is fully hidden.
   Reproduced at 1280x720 (tab stops 16-21), at 375x800 (stops 5-10) and on the empty-note doc at 1280 (stops 10-15; there only the bar covers, and `summary` 35-63 is mostly covered).
   Evidence: `ui1/focus-occluded-1280-main.png` (Artifacts `summary` is clipped under the pinned note), `ui1/focus-occluded-375-main.png`, `ui1/focus-occluded-1280-empty.png`.
   No `scroll-padding-top` exists in `_template/doc.html`. Only `.section-wrap` and the shared-note section have `scroll-margin-top`, so they protect section jumps but not focus targets inside a section.
   Fix: set `scroll-padding-top: var(--sticky-clearance)` on `html`. It must include the pinned note height, expanded or collapsed. Re-run the Tab sweep.
   Not a defect (false positives): the `toc-select` and `Shared note` toggle sit inside the bars, and the stretched `add-column-*` buttons are page-tall.

2. **Scroll-spy highlights the wrong section at the bottom of the page when the last section is short.**
   Doc: Big One (60 p), Big Two (60 p), Tiny Last (1 p). Scrolled to the bottom, Tiny Last is fully visible (`ui1/short-tail-bottom-1280.png`).
   The ToC highlight, the `toc-select` value and the breadcrumb all stay on "Big Two". Tiny Last can never become current.
   With long last sections (my 9-section doc) it works, so the existing test hides this.
   Fix: when `scrollY + innerHeight >= scrollHeight - epsilon`, make the last section current. Add a test with a short final section.

## Verified OK

- Thread bar is sticky at all five widths: top 0, height 56. Title and purpose line stay visible while scrolling.
- Breadcrumb section: at 20, 40, 60, 80 and 100% scroll at every width it equals the section under the spy line (below the bars).
- The ToC highlight has exactly one `aria-current` and matches the breadcrumb and the select. Bottom of page is correct when the last section is tall.
- ToC click at 1440 and 1280 (links) and at 1024, 768 and 375 (select): the target top lands at 104 with the bars at 96 (8 px gap).
- Pinned note expanded (404 px at 1440, 128 at 1280/1024/768, 164 at 375): the target lands 8 px below the pinned note every time.
- Pending proposal, note expanded or collapsed: same result. The "Proposal pending - review" badge is visible.
- The select is shown below 1280 and hidden at 1280 and above. The contents panel is shown at 1280 and above.
- No horizontal overflow: `scrollWidth == clientWidth` at all widths.
- Toggles: the pinned-note toggle responds to Enter and Space (`aria-expanded` flips, focus is kept). `#toc-toggle` responds to Enter and Space. A ToC link activated with Enter jumps correctly. The General `summary` toggles with Enter and Space (native `details`).
- Tab order is logical: ToC links, Shared note toggle, Hide contents, search, new section/note, then columns.
- Empty-note doc: purpose line hidden, no pinned note, bar 56 px. General and Artifacts start collapsed (also on the main doc). Clicking the General summary reopens it, and it stays open after reload because a draft exists.
- Comment boxes: `rows=1`, 38 px, grows to 118 px for 5 lines. Send is visible and aligned. The draft is restored after reload.
- Hostile first line `# <img src=x onerror=window.pwn=1> Plan`: `window.pwn` is undefined, the purpose line shows the escaped text, 0 `<img>` in bar and pinned note, no dialog.
- Scroll performance during a full scroll with `requestAnimationFrame`: p50 16.7 ms, p95 17.5 ms, max 33 ms, 0 frames over 50 ms, 0 long tasks (1280 and 375).
- Page errors: none (`pageerror` empty at all widths). Console shows only the Tailwind CDN production warning.

## Minor notes (not blocking)

3. One `404 Not Found` console resource error appears on the main doc at 1440 and 1280 (I did not identify the URL; the final re-check failed because the bundled Chromium is missing). Probably a favicon or similar. Please check and silence it.
4. At 375 the first column keeps the existing `min-w-[22rem]` (352 px + padding). Elements reach x = 408, so the card's right edge is clipped (`ui1/main-375-tocclick.png`). `scrollWidth` hides it. The `min-w-[22rem]` class pre-exists in master, so this task did not cause it. The breadcrumb truncates ("Review Multi S...") at 375, which is acceptable.
