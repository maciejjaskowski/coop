# UI review 2 - sticky-thread-header-and-toc-scroll-spy (commit ad0a931)

Verdict: **CHANGES REQUESTED** (1 defect, found in check 4). Round-1 items 1 and 2 are fixed.

Method: real Chrome (Playwright channel `chrome`), throwaway hub on port 8202 with its own data dir, stopped by PID.
The sandbox blocked local port binding, so hub, browser scripts and the `-m ui` runs were done outside the sandbox.
Docs: 12-section main doc (long note), empty-note doc, short-tail doc (Big One, Big Two, Tiny Last), bold/link/heading/duplicate/hostile purpose docs, proposal doc.
Screenshots and scripts: `tasks/review/sticky-thread-header-and-toc-scroll-spy/ui2/` (uncommitted).

## Changes requested

1. **Default-collapsed General and Artifacts open again on the first reload, with no user action and no draft.**
   Evidence (`ui2/ui2g.py`, bold doc, fresh browser context):
   - load 1: both `details` closed; localStorage `collapsed:true` for both.
   - load 2, 3, 4 (plain reload): both open; localStorage now `collapsed:false` for both.
   - Same on the empty-note doc and the short-tail doc.
   - Trace (`setItem` hook, link doc): at reload `applyCollapse` finds a render-time hash that differs from the stored hash (`zheqt7` vs `-tr0k2c`), takes the "changed since you looked" branch, sets `open` and stores `collapsed:false`. The `toggle` listener then stores a different hash again. In the bold doc the hash matches, but a stored `collapsed:false` still appears, so the `toggle` listener also writes the open state.
   - Effect: the "collapsed by default with the Click to add a comment hint" feature only works on the very first visit of a thread. Any later visit shows both sections open, so the space gain is lost. Round 1 only checked the first load.
   - Related: after typing a General draft and reloading, General opens (expected) but Artifacts opens too (not expected; it has no draft).
   - Fix: an untouched default-collapsed section must stay collapsed across reloads. For example, do not hash-force-open an entry whose stored state is the untouched default, or hash only content that really changed (not render-time attributes). Do not let the initial `toggle` event persist a state. Add a UI test that reloads a doc without drafts and asserts both are closed, and that a typed draft opens only its own section.

## Verified OK

1. **Tab sweep, no focus hidden behind the bars (round-1 item 1 fixed).** 70 Tab stops each, `elementFromPoint` at the visible centre of the focused element, outside the bars:
   - 1280 main (collapsed note, expanded note), 1280 empty, 1280 pending proposal (collapsed and expanded), 1024 and 768 main: 0 stops covered.
   - 375 main (collapsed, expanded), 375 empty, 375 proposal: no stop is covered by `#thread-bar` or `#pinned-note`. The only "hit elsewhere" cases are the `Looks good` section button (y 440) under the stretched `add-column-left` button; that is the page-tall column button already marked as a false positive in round 1. The focused control is at y 139 and below (bars end at 56 or 96). At 375 the column scrolls horizontally inside its scroller (pre-existing `min-w-[22rem]`); the focus stays visible (`ui2/tab375.png`).
2. **Short last section at the bottom (round-1 item 2 fixed).** Short-tail doc scrolled to the bottom and with the End key: breadcrumb, `toc-select` and ToC `aria-current` all say "Tiny Last", at 1280 and 375 (`ui2/short-bottom-1280.png`, `short-bottom-375.png`). Scrolling up 300 px returns to "Big Two".
3. **Landing after removing `scroll-margin`.** ToC link at 1440 and 1280, select at 1024, 768 and 375. Targets: General, Looks good, Rollout, Ops, last (Wrap), waiting for the smooth scroll to settle. The section wrapper lands 7.6 to 8.4 px below the bars every time, the section heading is fully visible, and breadcrumb equals the target (including the last section). Done with the note collapsed and expanded, and on the proposal doc.
   - "Proposal pending - review" button: it scrolls the shared-note section to 8.2 px below the 96 px clearance at all five widths (`ui2/review-1280.png`, `review-375.png`).
   - Hash jump: the template has no `location.hash` or anchor handling (ToC hrefs are `#`, wrappers have no `id`), so there is no hash jump to test. Navigation is `scrollToSection` and `scrollIntoView`, both covered above.
4. **Defaults, partial.** Fresh visit: General and Artifacts closed, each summary shows "Click to add a comment" and `+tag` (`ui2/default-main.png`, `default-empty.png`). Typing a General draft and reloading restores the text and opens General. The reload-without-draft failure is item 1 above.
5. **Purpose line.**
   - Plain first line: shown ("Decide the rollout plan") and equals the title context.
   - Heading first line (`## Heading first line`): purpose = next line ("more").
   - Bold first line and link first line, and a note with one line only: purpose is hidden because it duplicates the collapsed pinned note line. With the bold note expanded the purpose shows as plain text "Bold purpose here" (no markup).
   - Empty note: purpose hidden, pinned note hidden.
   - Hostile `# <img src=x onerror=window.pwn=1> Plan`: `window.pwn` undefined, text escaped (`&lt;img ...&gt;`), 0 `<img>` in bar and pinned note, no dialog (`ui2/purpose-host.png`).
6. **Overflow and errors.** At 1440, 1280, 1024, 768 and 375: `scrollWidth == clientWidth`. At 375 no element outside the column scroller is wider than the viewport (max right 375). No `pageerror` in any run. No HTTP status 400 or more and no console `error` on the doc page in my runs.
7. **`-m ui` files, one by one (all pass):** offline_outbox 2, persist_drafts 15, sent_comment_rendering 0 selected (3 deselected), pinned_note_and_proposal_diff 8, agent_liveness 3, history_search 9, sanitized_markdown 8, auto_growing_comment_box 6, contents_panel_layout 6, sticky_thread_header_and_toc_scroll_spy 40.

## Notes

- The new test file has 40 tests (31 in round 1), but none reloads a doc to check the default-collapsed state; that is why item 1 passes the suite.
- Round-1 minor items (favicon 404, 375 `min-w-[22rem]` clipping) are unchanged and out of scope.
