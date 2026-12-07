# UI review 1: show-error-when-a-shared-script-fails-to-load (commit 0503d4a)

Verdict: CHANGES REQUESTED (one medium finding; rest passes)

Method: Playwright (Chrome channel) against a throwaway hub on a free port. Pages: index, archive, doc. Languages: en, pl (localStorage). Widths: 1440/1280/768/375. Failures: abort of page-messages.js, abort of escape-html.js (all 3 pages x 2 langs x 4 widths = 48 runs), 404 of purify.min.js (doc), 404 of all `_template/*.js` (index). Screenshots: `screenshots-ui1/`. New UI test file: 15 passed.

## Passes
- Banner `#shared-script-error` appears in every case; exactly one per page; `role=alert`; a11y tree: `alert > paragraph + button "Reload"`.
- Text is translated (en/pl) from localStorage, also when page-messages.js itself fails.
- No horizontal overflow, banner inside the viewport at all widths.
- Reload button 44 px high at all widths (width 78-90 px).
- Contrast: text 8.71:1, button 6.29:1 (both >= 4.5).
- Focus: first Tab lands on Reload; visible Chrome auto outline (1px blue). Weak, see finding 3.
- Reload click retries: with the script available again, banner is gone and the page works (index, archive, doc).
- Healthy pages show no banner.
- doc.html does not load page-messages.js, so blocking it there correctly gives no banner (it loads purify.min.js + escape-html.js; both give the banner).

## Findings
1. MEDIUM - The banner is `fixed` at top and covers the first ~68 px of the page (index header and "Add group"/protocol links, doc title/breadcrumb; see `index-en-1440-block-page-messages.png`, `doc-pl-375-block-escape-html.png` where the title "Failing Script" is cut by the banner). Content under it cannot be read or reached. Suggest in-flow banner (sticky/relative, pushes content) or body top padding. Note: index body is `h-screen overflow-hidden`, so an in-flow banner needs the layout to shrink (use `h-[calc(100vh-banner)]`) or keep fixed plus offset.
2. LOW (judged severity of the known limit) - page-messages.js failure on index/archive: Tailwind CDN still loads here, so the page is styled, not "unstyled" as the task note says, but every label, button and heading is empty (no text; index shows blank inputs and an empty purple button, archive an empty body). The banner clearly explains and offers Reload, so a user is not stuck; severity low. Real unstyled body only when the Tailwind CDN also fails (out of scope). With finding 1 fixed, acceptable.
3. LOW - Focus indicator on Reload is the browser default 1px outline on a rose-700 button inside a rose-50 bar; low visibility (see screenshot index-en-1440-block-page-messages.png). Suggest `focus-visible:ring-2 ring-offset-2`. Not blocking.
4. INFO - The task note says template number 112 may clash; not a UI matter.
