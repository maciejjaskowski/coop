# UI Inventory

A technical-level inventory of the hub's three existing UI files
(`index.html`, `archive.html`, `_template/doc.html`), meant to drive the
planned React rework. This is the implementation-detail counterpart to
`agents/prd.md` section 4 — same ordering, one level deeper. Use this to
decide what a replacement component needs to replicate: which DOM/JS
currently implements a capability, what state it reads/writes, what (if
any) keyboard interaction exists today, and anything about its layout/
responsiveness behavior worth knowing before rebuilding it.

No shortcut key exists anywhere in this app except one: `Ctrl`/`Cmd`+`Enter`
inside a comment/subthread/new-section textarea submits that form
(`onkeydown` handlers in `commentBlock()`, `newSubthreadForm()`,
`newSectionForm()` in `_template/doc.html`). Every other interaction below
is mouse-only — collapsing a section, switching a tab, dragging a column,
clearing a listener, archiving a doc, etc. all require a click. This is
called out again inline per-section as "Keyboard: none" so it's easy to
grep for everything the rework needs to newly support.

The three pages (`index.html`, `archive.html`, `_template/doc.html`) each declare the tab icon in the head with
`<link rel="icon" type="image/svg+xml" href="/favicon.ico">` (template v77). A head script (template v95)
strips the page file (`/<slug>/doc.html`, `/archive.html`, `/archive`, `/index.html`) from `location.pathname`
and sets the href to `<path prefix>/favicon.ico`, so a hub behind a path prefix requests the hub favicon route.
Without a prefix the href stays `/favicon.ico`. Limit: a path prefix whose last segment is `archive`, `index.html` or `doc.html` is mis-stripped (a hub root at `/team/archive/` gives `/team/favicon.ico`, a 404), because `location.pathname` alone cannot tell it from the archive page; the same prefixes already break the absolute `/api/...` fetches. The same head script defines `PATH_PREFIX` (template v107): every `/api/...` fetch, the shared `/_template/...` script loads (script elements created by `loadSharedScripts`, v109), the thread links, the doc iframe `src` and the static nav links (`data-route`) are built from it. Without a prefix `PATH_PREFIX` is empty and every URL is unchanged. From template v109 the page's main script sits in a `text/plain` block (`#page-main-script`) and `runPageMainScript` runs it once the shared scripts have loaded in order (`async = false`); no page uses `document.write`. Leading slashes of `location.pathname` collapse to one before the page file is stripped (template v111), so `PATH_PREFIX` never starts with `//` and no URL built from it leaves the page origin. From template v117 a failed shared script shows a `role="alert"` banner at the top of index, archive and doc pages (`#shared-script-error`: text `page.shared_script_failed`, a 44 px Reload button `page.shared_script_reload`, texts in the page language); the page main script does not run. `MESSAGE_CATALOGS` of `_template/doc.html` sits in its own classic script before the main script so the loader can read it.
The banner sits in the page flow at the top of the body (it pushes content down; index body is a flex column so the two panes shrink); the Reload button has a `focus-visible` ring (rose-900, 2 px, offset on rose-50). The `interactive-doc-lang` key is deliberately repeated in the loaders (`LOADER_LANGUAGE_KEY` in index, archive and doc), in `PAGE_LANGUAGE_KEY` of `page-messages.js` and in `UI_LANGUAGE_KEY` of the doc main script: the loader must read the language when `page-messages.js` is the script that failed. Change the key in all copies together.

There is no WebSocket/SSE (ADR 0002): every live-looking update on every
page is a plain `setInterval`/`setTimeout` + `fetch` loop. A slow/laggy
connection shows up as a stale screen for up to the poll interval, not an
error, until a request actually fails.

## 1. Home page / split-pane view (`index.html`)

### 1.1 Thread list + grouping

- Implemented by `load()` (fetches `GET /api/docs` + `GET /api/groups` in
  parallel) and `docCardHtml(d)` for each card.
- Reads per doc: `slug`, `title`, `group`, `has_unread`, `tag_counts`
  (`done`/`in-progress`/`waiting-for-reply`), `work_status_counts`
  (`not_started`/`queued`/`in_progress`/`finished`), `listeners[]`
  (`{agent_id}`).
- Groups are client-computed from the flat doc list: a group's sort rank is
  the lowest index among its member docs (docs already arrive sorted
  most-recent-first from the server); a group with no docs yet sorts last,
  alphabetically. Ungrouped docs render under a synthetic "No group"
  heading.
- Whole list (and the groups list) is rebuilt via `list.innerHTML = ...` on
  every poll tick — no keyed diffing, so any in-progress typing in this
  pane (there is none today besides the new-doc form, which isn't inside
  `#list`) would be lost on every poll if it existed there.
- Poll: `setInterval(load, UI_CONFIG.list_poll_ms)` — `ui.list_poll_ms = 3000`ms, independent of the doc page's
  2.5s.
- Keyboard: none (click-only: thread link, "+ Add thread" per group,
  "Archive" button, listener's "×" clear button).
- Responsiveness: left pane is `w-full max-w-96 min-w-0 shrink` (24rem at
  768 px and wider; shrinks to the viewport on a phone, so the page has no
  sideways scroll at 375 px). The right pane is `min-w-0 overflow-hidden`
  and the header row wraps (`flex-wrap gap-2`).
- Phone layout (<= 767 px, Tailwind `max-md`; `isPhoneLayout()` reads the hidden
  `#phone-layout-probe`, which shows under `max-md`, so JS and Tailwind share one
  breakpoint): `selectDoc` with a
  slug collapses the left pane (not saved to `leftPaneCollapsed`), so the doc
  view takes the full width. The collapse toggle (`#toggle-left-pane`) is
  `max-md:w-11` (44 px) and is the way back to the list. At 768 px and wider
  nothing changes.
  A window `resize` that moves the probe across the breakpoint re-applies the list state: into the phone layout
  with a thread open the list collapses (not saved); back to 768 px and wider the list returns to the
  stored `leftPaneCollapsed` choice. With no thread open it stays as it is on a phone.
- Every poll re-fetches and re-renders the entire list HTML (not
  incremental), so a large number of docs means a full string rebuild +
  innerHTML replace 3x/minute.

### 1.1a Settings gear and language switcher (template v120)

- `#settings-toggle` (gear glyph, `aria-expanded`, `aria-controls="settings-panel"`, name `index.settings_title`) in the
  header row of the left pane, left of the protocol link. It is 32 px square at 769 px and wider and 44 px square at
  768 px and below (`min-h-8 min-w-8 max-[768px]:min-h-11 max-[768px]:min-w-11`; 768 px is the touch-target width, not the phone layout breakpoint); it has a 2 px indigo `focus-visible` outline.
- `#settings-panel` (hidden until the gear is clicked; Escape closes it and returns focus to the gear) holds
  `#language-switcher` with one `button.language-option[data-language]` per catalog language, labelled `language.name.*`
  and `aria-pressed` on the active one (white on indigo-600, 6.3:1). Same size rule as the gear.
- A click calls `setPageLanguage(language)`: `writePageLanguage()` (page-messages.js, key `interactive-doc-lang`),
  `applyPageMessages()`, `renderLanguageSwitcher()`, the shown slug notice (`showSlugNotice(shownSlugNotice)`), `load()`.
  The list, its cards, the page title and the notice relabel at once.
- Archive (`archive.html`) and not-found (`_template/not-found.html`) pages have no language control; they read the
  stored language. An open thread in the right-hand iframe redraws in the new language at once: its `storage` event
  listener (template v127) calls `redrawInUiLanguage()`.

### 1.2 Split-pane selection & in-place doc loading ("one" view, ADR 0045)

- `selectDoc(slug, {pushState})` swaps `#doc-frame` (an `<iframe>`)'s `src`
  to `/${slug}/doc.html`, toggles `#right-empty` placeholder, and
  `history.pushState`s `?doc=<slug>` so the URL reflects the open thread.
  `popstate` listener reverses this for back/forward.
  `currentSlug` is read once from `?doc=` on load.
- Each thread-open is a **full iframe navigation** — the whole `doc.html`
  document (plus its CDN scripts: Tailwind, d3, marked, mermaid)
  reloads from scratch every time the owner switches threads, there is no
  persistent/cached doc view. On a slow connection this is the single
  biggest latency source when hopping between threads.
- `highlightSelected()` re-applies a selected-ring class to the matching
  `[data-thread-card]` after every list rebuild.
- Each card shows the title (`[data-thread-title]`) and the slug
  (`[data-thread-slug]`) on separate truncated lines (`truncate`, ellipsis);
  both carry the full text in a `title` attribute. `#left-pane` is at most
  the viewport width minus the 16 px toggle (`max-w-[calc(100%-1rem)]`) and
  `#right-pane` has `min-w-0 overflow-hidden`, so `/` has no sideways scroll
  at 375 px.
- Keyboard: none. Middle-click/`Cmd`/`Ctrl`/`Shift`-click on a thread link
  is explicitly let through to open a new tab instead of being intercepted
  (`thread-link` click handler checks `e.metaKey||e.ctrlKey||e.shiftKey||e.button===1`).

### 1.3 Per-thread scroll position restoration

- `localStorage` key: `scrollPos:<slug>` (`SCROLL_KEY_PREFIX`).
- `attachScrollTracking(frame, slug)` adds a debounced (200ms) `scroll`
  listener on the iframe's `contentWindow`; `flushCurrentScrollPos()` saves
  synchronously right before swapping the iframe away and on
  `beforeunload`.
- Restore happens twice: immediately on iframe load, and again after a
  fixed 600ms (`setTimeout(restore, 600)`) to win against `doc.html`'s own
  first-render possibly resetting scroll — a hardcoded timing assumption,
  not an actual "render settled" signal; a React rework should replace this
  with a real post-render hook instead of a magic delay.
- Responsiveness: this duplicated-restore-after-fixed-delay approach is
  fragile over a slow connection where `doc.html`'s first paint (which
  depends on CDN script load + first `/api/state` response) could take
  longer than 600ms.

### 1.4 Left-pane collapse

- `localStorage` key: `leftPaneCollapsed` (`"1"`/`"0"`).
- `applyLeftPaneCollapsed(collapsed)` toggles `.hidden` on `#left-pane` and
  flips the toggle button's glyph (`◂`/`▸`).
- Keyboard: none.

### 1.5 New doc / new group creation

- `createDoc(title, group)` → `POST /api/docs {title, group?, language}` (`language` is `pageLanguage()`); on success
  calls `showSlugNotice(data)`, `selectDoc()` and `load()`.
- `#new-doc-notice` (`role="status"`, amber, wraps long slugs) is shown by
  `showSlugNotice` when the response has `slug_shortened: true`, and hidden
  otherwise. The submit handler hides it before each create.
- `#add-group-btn` click → `prompt()` for a group name → `POST /api/groups`.
- Per-group "+ Add thread" buttons also use `prompt()` for the title, then
  `createDoc()`.
- All three creation flows are native `prompt()`/form dialogs — no inline
  form-with-preview pattern here (unlike actions/sections on the doc page).
- Keyboard: form submits on native Enter (regular `<form>` submit), nothing
  custom.

### 1.6 Archiving a doc / clearing a listener (from the home page)

- `POST /api/docs/archive {doc, archived:true}` then `load()`.
- `POST /api/listeners/clear {doc, agent_id}` then `load()`.
- No optimistic UI here — both wait for the full `load()` round-trip (fetch
  + re-render) before the change is visible, unlike the doc page's
  optimistic-echo patterns (§5, §9, §16 below). On a slow connection this
  reads as the whole list "flickering" rather than one row updating.

- Card HTML (`docCardHtml()`, group headers, listener chips) escapes title,
  slug, group and agent id with a local `escapeHtml()`; the slug in the link
  and in the frame `src` is URL-encoded (ADR 0051).

## 2. Archive page (`archive.html`)

- Every text comes from the message catalog (ADR 0054): static markup uses `data-i18n-text`, and the card button uses `t("archive.unarchive")`.
- Single-purpose, much simpler than `index.html`: `load()` fetches
  `GET /api/docs?archived=1`, renders a flat (non-grouped) list via one
  `list.innerHTML = docs.map(...).join("")` template, shows a `group` pill
  per card if present. Every interpolated field (title, slug, group) goes
  through a local `escapeHtml()`, so a title is always shown as text (ADR 0051).
- "Unarchive" button → `POST /api/docs/archive {doc, archived:false}` →
  `load()`. No optimistic update, same full-list-rebuild pattern as index.
- Poll: `setInterval(load, UI_CONFIG.list_poll_ms)`, same cadence as the home page.
- No split-pane behavior, no iframe, no scroll restoration, no collapse —
  clicking a thread link navigates away to `/${slug}/doc.html` directly
  (leaves the archive page entirely, unlike index.html's in-place open).
- Keyboard: none. No responsiveness concerns beyond the generic full-list
  rebuild on every poll (list is expected to be small/rare).

## 2b. Not-found page (`_template/not-found.html`)

- Static page served with status 404 by `GET /<slug>/doc.html` for an unknown
  slug or a slug outside `[a-z0-9-]+`. It holds no request data.
- Centered card: "404" label, heading "Thread not found", one sentence, and a
  "Back to all threads" link to `/`. The link is at least 44 px high and shows
  a focus ring.
- Texts come from the message catalog (ADR 0054, keys `notfound.*`): the hub fills `{{MESSAGE_CATALOGS}}` and `/_template/page-messages.js` applies `data-i18n-text` in the UI language. No polling. Tailwind comes from the CDN, like the other pages.

## 3. Doc page (`_template/doc.html`) — shell & polling

- One shared Jinja-free template string (`{{DOC_TITLE}}`/`{{DOC_SLUG}}`
  placeholders filled server-side at request time per ADR 0038 — the file
  is served live, not copied per-doc). The server HTML-escapes the title before substitution, so a title is always shown as text. `DOC_SLUG` is a JS const used in
  every `fetch()` call and every `localStorage` key on this page.
- The page `<h1>` has `min-w-0 break-words` (template v89): an unbroken long title wraps, the page does not scroll sideways at any width, and the language switcher and the search box stay on screen.
- Static chrome strings (ADR 0054, template v91): the keys are in
  `MESSAGE_CATALOGS` of `_template/doc.html` (`en` first, then `pl`; the same
  key set, checked by `tests/test_0054_catalog_keys.py`;
  `tests/test_0054_no_hard_coded_visible_strings.py` fails on a user-visible
  literal outside the catalogs, rule in `agents/TESTING.md`). Key groups: `common.*`
  (Send, Save, Cancel, Create, Edit, Delete, Fold, Unfold), `thread.*`, `toc.*`,
  `sensitive.*`, `search.*`, `controls.*` (toolbar), `listeners.*`, `reply.*`,
  `comment.*`, `action.*`, `section.*`, `note.*`, `shared_note.*`, `history.*`,
  `change.*`, `resolve.*`, `tag.*`, `meta.*`, `column.*`, `drag.*`, `metrics.*`,
  `tasks.*` (heading, status labels, summary), `attach.*`, `offline.*` (banner), `status.*` (`#status` line). Static markup carries `data-i18n-text`,
  `data-i18n-title`, `data-i18n-aria-label` or `data-i18n-placeholder`;
  `applyStaticChrome()` fills them at load, at the end of `render()` and on a
  language switch (so a half-typed form keeps its text). Markup built in JS uses
  `tHtml(key)` (`t()` plus `escapeHtml`); `confirm()` and `prompt()` texts use
  `t()`. Dynamic strings (template v107) are in the catalogs too: `send_status.*`, `agent_state.*`, `agent.*` (silent), `discussion.*` and `implementation.*` (status labels), `time.*` (relative ages; `time.days_ago` and `time.age_days` have the Polish `one`, `few`, `many`, `other` forms), `search.failed`, `tag.saving`, `resolve.save_failed`, `metrics.tokens` and `metrics.errors_title` (plural), `attach.images_only`, `attach.upload_failed`, `author.*`, `history.version_*`, `history.range_version_*` (template v118: the version names inside `history.changes_from_to`, in the genitive in Polish: "Zmiany od wersji 1 do bieżącej"), `history.changes_from_to`, `history.by_author`, `shared_note.last_saved`, `shared_note.never_saved`, `shared_note.proposed_*` (template v119: the `{age}` of these three keys comes from `updatedAgoLabel()` -- "just now", "5m ago" -- the label of the updated marker; the contents list rows keep `relativeTimeLabel()`), `shared_note.section_title` (template v113: the title of the shared note section comes from this key, through `sectionTitle(section)`, in the section, contents list, section select, thread bar, evidence links, history search hits and resolve error, so the stored default Polish title `Notatka wspólna` follows the UI language), `column.width_short_*`. `tHtmlParams(key, htmlParams)` (named `tMarkup` before template v130) fills placeholders of a catalog text with HTML that the caller already escaped (for a bold version name). A language switch redraws the metrics widget and the sparkline tooltips from the last data, so `metrics.cache_title` follows the switch at once.
- Language switcher (ADR 0054, template v83): `#language-switcher`, a `role="group"` in
  the page header row next to the status text (not in the sticky thread bar, so a long title keeps its width at 375 px), holds one toggle button per
  `MESSAGE_CATALOGS` language (`pl` "Polski", `en` "English"), built by
  `renderLanguageSwitcher()`. The active language has `aria-pressed="true"`
  and the choice also sets `<html lang>`. A click calls `setUiLanguage()`:
  it writes `localStorage["interactive-doc-lang"]` (a storage failure is
  logged and the switch still applies), redraws the switcher and calls
  `updateOfflineBanner()` and `render(lastState)`, so no reload happens
  (`datumKey()` folds in `uiLanguage()`, so each section is rebuilt). A `storage` event for the same key from
  another document (the index page switcher; template v127) runs the same redraw through `redrawInUiLanguage()`. The
  switcher is in the first-paint markup, so it shows the browser language
  until a choice is stored. Keyboard: Tab to a button, Enter or Space
  switches; focus stays on the pressed button (buttons are updated in
  place) and shows a 2px outline. Touch target: 24 px high above 768 px,
  44 px by 44 px at 768 px and below. Static chrome strings (template v91) and dynamic strings (template v103:
  status labels, errors, toasts and counts) are in the catalogs and change on a switch. From the xl breakpoint (1280 px)
  the header row does not wrap (the search box shrinks), so the switcher adds no height above the first section.
- The display timings come from the `ui` section of `config.yaml` (env `INTERACTIVE_DOCS_UI_<KEY>`), injected as `UI_CONFIG`. Doc page (`_template/doc.html`, template v110): poll intervals, ToC clock, search debounce and highlight, resolve save error toast, hand-over copied and confirm times. Index page (`index.html`): `ui.list_poll_ms = 3000`, `ui.scroll_save_delay_ms = 200` and `ui.scroll_restore_delay_ms = 600`. Archive page (`archive.html`): `ui.list_poll_ms = 3000`.
- Four independent polling loops run concurrently on every open doc tab,
  each its own `setTimeout`/`setInterval` + `fetch`, no shared scheduler:
  - `poll()` — `ui.poll_ms = 2500`ms — `GET /api/state?doc=` +
    `GET /api/actions?doc=` (via `Promise.all`), drives nearly everything
    (§4–§11, §13).
    `poll()` keeps one timer (`statePollTimer`): it calls `refreshState()` (the
    fetch and render, no timer), clears the timer, then sets one new timer. Hand-over actions
    (`postHandOverJson`, so `startHandOver` and `stopHandOverAgent`) call `refreshState()` too, so
    they never add a second poll chain (template v134, ADR 0056).
  - `pollNotes()` — `ui.notes_poll_ms = 15000`ms — `GET /api/notes?doc=`
    (§13).
  - `pollMetrics()` — `ui.metrics_poll_ms = 300000`ms (5 min) —
    `GET /api/metrics?doc=` + one `GET /api/metrics/cache-creation-series`
    per agent (§16).
  - `pollTasks()` — `ui.tasks_poll_ms = 5000`ms — `GET /api/tasks?doc=`
    (§17).
  - Plus a clock-only `setInterval` (`ui.toc_clock_ms = 30000`ms) that just
    re-renders the ToC's relative-time labels from already-fetched
    `lastState`, no network call.
- A failed `poll()` sets `#status` to the `status.disconnected` text ("disconnected — retrying…") and
  retries unconditionally at the same fixed 2.5s interval — no backoff, no
  jitter, no connection-quality signal beyond that one text string. On a
  flaky connection this means up to ~24 requests/minute from this one loop
  alone regardless of failure rate.
- Render pipeline: `render(state)` rebuilds column skeletons, then
  `renderSectionsInto()` per column does a **keyed d3 join** on
  `div.section-wrap` (keyed by section id) — a section's DOM subtree is
  only touched (`innerHTML` rebuilt) when `datumKey(d)` (a big JSON-stringify
  of the section plus every piece of relevant transient UI state — see
  §12) differs from the cached value on that wrapper node. This is the
  mechanism that keeps one section's in-progress typing alive while
  another section's poll-driven update lands.
- External dependencies loaded via CDN `<script>` tags on every single doc
  open (not bundled/cached locally): `cdn.tailwindcss.com`,
  `d3@7`, `marked@15.0.12` (pinned since template v114), `mermaid@10`. All four are
  render-blocking for first paint; over a slow/high-latency connection this
  is the dominant first-load cost, independent of `/api/state`'s own
  latency. `marked` is pinned (template v114) so its renderer token shape
  cannot drift; `mdRenderer.del` and `mdRenderer.code` take only the token object, with no string-signature fallback. The
  sanitizer (DOMPurify 3.5.1) is not on the CDN: it is served from
  `/_template/vendor/purify.min.js` (ADR 0051). The shared `escapeHtml` is served the same way from
  `/_template/escape-html.js` (also loaded by the list and archive pages).

## 4. Thread organization: sections, items, tabs, subthreads, columns

### 4.1 Sections, items (nesting)

**Not carried forward:** sections become the only addressable unit in the
rework — no nested items/subthreads (see CONTEXT.md's Item and Subthread
entries, both marked removed-in-rework, and `agents/prd.md` §4.2.1). The
nesting behavior documented below is for reference only, since it's still
live in `_template/doc.html`.

- `sectionHtml(s)` / `itemHtml(i)` render a section/item as the same shape
  recursively (`i.items` can nest to any depth) — both read/write the same
  `state.json` shape: `{id, title, html, comments[], replies[], history[],
  tags[]?, discussion_status?, implementation_status?, awaiting_user_input?,
  agent_id?, task?, verification?, report?, items?[]}`.
- Collapse/expand is a `<details data-collapse-id="<id>" data-content-key>` per
  section/item; see §12.1 for persistence and the collapse controls.
- Keyboard: none (native `<details>` toggle is click/Enter-on-focused-
  summary only, not wired to any app-level shortcut).

### 4.2 Tabs

**Not carried forward:** tabs are removed in the rework (see CONTEXT.md's
Tab entry, marked removed-in-rework, and `agents/prd.md` §4.2.1's
terminology note). Documented below for reference since the current
implementation still exists in `_template/doc.html`.

- `sectionTabBar(s)` / `activePane(s)` / `selectSectionTab()`. A section
  opts in by carrying `s.tabs = [{id, title, items?, html, ...}]` in
  `state.json`.
- State: `activeTabs` — an in-memory (not persisted, not localStorage) JS
  object keyed by section id → active tab id. **Lost on page
  reload/iframe-reopen** — reopening a thread always shows each tabbed
  section's first tab again, never the last one the owner was looking at.
  This is a gap worth deciding on deliberately in the rework (persist like
  collapse state, or intentionally keep ephemeral).
- Switching a tab re-renders only that one section's wrapper directly
  (`wrapper.innerHTML = sectionHtml(s)`), not a full `render()` pass.
- Tab titles go through `escapeHtml()`; the section and tab ids ride in
  `data-tab-section-id` / `data-tab-id` and the handler reads them from
  `this.dataset`, never from an interpolated `onclick` string (ADR 0051).
- Keyboard: none (tab buttons are plain `<button>`, no arrow-key
  tablist semantics).

### 4.3 Subthreads

**Not carried forward:** subthreads are removed in the rework (see §4.1's
note above). Documented below for reference since the current
implementation still exists in `_template/doc.html`.

- `newSubthreadForm(target)` / `submitNewSubthread()`; posts
  `POST /api/comment {doc, section_id: target.id, text, new_item_title,
  parent_comment_id?}` — the server (agent-side convention, not this file)
  turns this into a new nested item.
- `openSubthreadFor(targetId, commentId)` pre-fills the hidden
  `parent_comment_id` input when launched from a bubble's "↳ reply as
  subthread" link (only shown once a comment/pending-comment has an id —
  see `bubble()`).
- No optimistic rendering of the new subthread itself (unlike a plain
  comment) — the form just disables its fields and waits for the next
  `poll()` to show the new item once the agent creates it.
- Keyboard: `Ctrl`/`Cmd`+`Enter` submits (same pattern as comment forms).

### 4.4 Column / board layout (ADR 0023)

- Entirely client-side presentation state, never touches `state.json`.
  `localStorage` key: `interactive-doc-layout:<DOC_SLUG>` (`LAYOUT_KEY`),
  shape `{columns:[id...], titles:{id:label}, assignment:{sectionId:colId},
  collapsed:{colId:bool}, order:{colId:[sectionId...]}, widths:{colId:
  "narrow"|"normal"|"wide"}}`.
- `buildColumnSkeleton()` builds each column's DOM once; drag-and-drop is
  native HTML5 DnD (`draggable`, `dragstart`/`dragover`/`drop` on each
  column's `.column-sections` container) — `moveSectionToColumn()`
  physically re-parents the existing section wrapper node (not
  destroy/recreate) so in-progress typing in a dragged section survives
  the move.
- Column width is a 3-level cycle (`cycleColumnWidth()`:
  narrow/normal/wide, click-to-cycle button, no direct drag-resize).
  `COLUMN_WIDTH_SPEC` sets `flex-grow`/`flex-basis`/`min-width` inline per
  level (`narrow` 16rem, `normal` 22rem, `wide` 34rem floor).
- Full column-management control surface, independent of drag-and-drop and
  of the width cycle above:
  - **Add column**: two always-visible buttons in the new-section toolbar
    (`#add-column-left`/`#add-column-right`, labelled "+ Column left/right") call `addColumn("left"|"right")`
    — `prompt()`s for a name, then unshifts/pushes the new column id into
    `layoutState.columns`. Deliberately two row-level buttons rather than a
    per-column insert-here control, since a drag can already move any
    section next to any column.
  - **Collapse toggle** (◂/▸ button, `.column-collapse-toggle` →
    `toggleColumnCollapse(colId)`): flips `layoutState.collapsed[colId]`
    and re-renders. Independent of `cycleColumnWidth()` — collapsing and
    un-collapsing a column leaves its stored width untouched, so it's
    restored exactly as it was.
  - **Remove column** (`.column-remove` → `removeColumn(colId)`): refuses
    to remove the last remaining column; otherwise reassigns every section
    in `layoutState.assignment` pointing at `colId` to the first other
    column found (not necessarily `"main"` — just whichever column happens
    to come first), then deletes the column's `collapsed`/`titles`/`widths`
    entries and drops it from `layoutState.columns`.
  - **Empty-column placeholder**: `renderSectionsInto()` appends a
    `.column-empty-hint` div ("Drop a section here", dashed border) into any
    column with zero sections, removing it again once a section lands —
    keeps an empty column a visible, droppable target instead of looking
    broken or disappearing.
- An unassigned section always falls back to the `"main"` column
  specifically (not `columns[0]`) to avoid silently orphaning sections when
  a new column is unshifted to the front.
- Keyboard: **none** — no keyboard-driven reorder/move-between-columns
  path exists at all; drag-and-drop is the only mechanism, which is both
  mouse-only and a known accessibility gap to fix in the rework.
- Responsiveness: `#columns`' parent row is `overflow-x-auto` — once
  columns' summed `min-width` floors exceed the viewport, the row scrolls
  horizontally rather than compressing further (by design, per the file's
  own v19/v20/v21 history). On a narrow/mobile viewport with more than one
  or two columns this means horizontal scrolling is the norm, not an edge
  case — there is no responsive single-column-on-mobile fallback.
- Wide content: a section's content block (`.prose`, in a section body and in a tab pane) is
  `overflow-x-auto`, so a very wide unbreakable table scrolls inside its section card and does
  not make the columns row or the page scroll sideways (375 px included).

### 4.5 Table of contents (ToC)

- `renderToc(state, groups)` renders into `#toc`, built from the same
  `groups` (per-column section lists) `render()` just computed — so it
  always matches the current column layout, no separate state.
- Per entry (`tocEntryHtml`): a dot (unread and/or awaiting-user-input,
  `tocDotHtml()`), relative timestamp of the latest reply anywhere under
  that section (`sectionTocMeta()`/`relativeTimeLabel()` — "0h01" format
  under 24h, "`N`d" after), and a second line of tag/status chips
  (`tocEntryMetaHtml()`) when present.
  A tag chip wraps (`max-w-full break-all`, `data-toc-tag-chip`) so a very long tag
  stays inside the panel and does not widen it (ADR 0051).
  Every chip of a contents row carries `.toc-chip`: its radius is half of `--toc-chip-line-height`
  (1.25rem), so a one-line chip is a pill and a chip that wraps to several lines is a rounded
  rectangle, not an oval (ADR 0054).
- `relativeTimeLabel()` output is a point-in-time computation, kept fresh
  purely by the independent `ui.toc_clock_ms` (30s) re-render — this is a
  local-only re-render, no network call. Its day boundary is the named constant `MINUTES_PER_DAY` (template v112).
- Layout: `#toc-panel` is a sticky `<aside>` in its own flex column left of
  the thread column, so it never overlaps content. `#toc-toggle` (next to
  `#status`) hides/shows it; state persists in `localStorage` key
  `coop.toc.collapsed`.
- Visibility: `#toc-panel` is `hidden xl:flex` — only shown at Tailwind's
  `xl` breakpoint and above. A narrower window gets `#toc-select` (a jump
  list in `#thread-bar`) instead.
- Thread bar: `#thread-bar` is a sticky header, at most 56 px high, full
  width above the panel and the thread column. It holds `#thread-bar-title`,
  `#thread-bar-separator`, `#thread-bar-section` (breadcrumb),
  `#thread-purpose` (first non-heading line of the shared note, markdown
  marks stripped by `cleanMarkdownLine()`, set with `textContent`; hidden when
  empty or when the collapsed `#pinned-note` shows the same line) and
  `#toc-select`, all in `#thread-bar-text`, and the `#thread-bar-stop-listeners` stop control at the right end of the bar (template v116, see Listeners below). `#toc-panel` sticks below it (CSS variable
  `--thread-bar-height`).
  `#pinned-note` stacks below the bar; `--sticky-clearance` (see Pinned note,
  section 14) is the `html` `scroll-padding-top`
  (sections carry no `scroll-margin-top` of their own, so the two never add up), so focused controls are not hidden by either bar.
- Scroll-spy: `updateScrollSpy()` runs on scroll (one `requestAnimationFrame`
  per frame), resize and every `renderToc()`. It picks the current section
  (the last section whose top is above max(thread bar bottom, pinned note
  bottom) plus `SCROLL_SPY_MARGIN_PX`; at the page bottom the lowest section),
  returns early when it did not change (`renderToc()` forces a refresh), sets the breadcrumb, adds `toc-current` and
  `aria-current="location"` to its ToC entry and selects it in `#toc-select`.
- Defaults: an untouched `general` or `artifacts` section (no comments,
  replies, items or tabs, in a thread that has at least one other section besides the shared note) carries `data-default-collapsed` and starts
  collapsed when no collapse state is stored. The first render stores that
  collapsed state. A stored collapsed state always wins (see §12.1), so on
  reload the section stays collapsed while the stored state is collapsed, even
  after a comment, reply, item or tab made it no longer untouched. A reply, item
  or tab change (not a comment: `contentKeyOf()` ignores comments) shows the
  updated dot in the summary (intended); with "Auto-open on new reply" on, it
  opens the section. What opens it otherwise: the owner clicking the
  summary (the toggle is then stored), a ToC click (`scrollToSection()`),
  restoring an unsent Draft into it (`restoreDrafts()`), opening a change diff
  and a search hit inside it, and Expand all. Its summary shows
  "Click to add a comment" while it is untouched: clicking the heading opens it, which is
  how a first comment is started.
  The comment box starts at `rows="1"` and grows (`autoGrowCommentBox()`).
- Keyboard: none (click a ToC entry to `scrollToSection()`, which also
  force-opens the section if collapsed).

## 5. Commenting (comment box + thread)

- `commentBlock(target)` is shared verbatim by every target (section, tab
  pane, item at any depth) — one implementation, not duplicated per level.
- The Send button carries the Tailwind classes `max-md:min-h-[var(--touch-target-phone)]` and
  `max-md:min-w-[var(--touch-target-phone)]`: below 768 px (Tailwind `max-md`, max-width 767 px)
  it is at least 44 px high and wide (Touch target principle, template v68); from 768 px up it
  keeps the 66x38 px size.
- The five toolbar buttons (`#add-column-left`, `#add-column-right`, `#collapse-all`, `#expand-all`,
  `#hide-outdated`) carry the same two `max-md` classes: below 768 px each is at least 44 px high and
  wide (template v78); from 768 px up they keep their 26 px height.
- The "Auto-open on new reply" label (`#auto-open-on-reply-label`, wraps the `#auto-open-on-reply`
  checkbox) carries the same two `max-md` classes: below 768 px label and checkbox form a hit area at
  least 44 px high and wide (template v87); from 768 px up it keeps its 24 px minimum height. The 16 px
  checkbox itself does not grow. At exactly 768 px the desktop size applies (same limit as the buttons).
- State read: `target.comments[]` (`{id, text, ts}`), `target.replies[]`
  (`{id, text, ts}`), merged and sorted **newest-first**
  (`.sort((a,b)=>(b.ts||"").localeCompare(a.ts||""))`) — chronological
  append order is preserved only in the underlying storage, not on screen.
- Evidence (ADR 0055): `bubble()` appends `evidenceHtml(entry.evidence)` to an
  agent reply. A `url` is a link (new tab, `noopener`) only for `http(s)`;
  a `section_id` is an in-app link (`openEvidenceSection()`) that opens the
  section or tab pane; anything else is inert text. A fold hides it with the body.
- Optimistic echo: `pendingComments` (module-level object, keyed by target
  id, not persisted — lost on reload) holds `{id, text, ts}` entries shown
  immediately with an amber "wysłano, czeka na odczytanie" tag
  (`postCommentText()`); `purgeConfirmedPending()` drops an entry once a
  comment with the same client-generated id appears for real in
  `state.json` (id is a `crypto.randomUUID()` the server is told to keep,
  not generate its own).
- Unread "NEW" badge on a reply: driven by `unreadReplyIds` (a `Set`
  rebuilt every poll from `state._unread_reply_ids`, a response-only field
  — viewing the page is literally what clears it server-side, see ADR
  0018). This is a one-time badge, not a persistent counter — see §11, which
  also covers the confirmed rework change to this clearing behavior.
- The status labels of a pending comment ("sent, waiting for the agent to read it") and the tag
  editor's "saving…" (§9) are in the message catalog (`send_status.*`, `tag.saving`;
  template v103, ADR 0054), in Polish and English. The static chrome is in the catalog since template v91.
- Bubble header shows the comment time (`formatCommentTime()`): "14:32"
  today, "yesterday 14:32", "Mar 1 14:32" older, in local time and the UI
  language; the full ISO `ts` is the `<time>` tooltip. The UI language is
  `localStorage["interactive-doc-lang"]` (key confirmed by the owner 2026-12-06), then `navigator.language`, then English
  (`catalogLanguage()` for both `Intl` and the message catalog, so the formats are `pl` or `en` even when the browser language is another; `formatNumber()` groups digits and sets the decimal separator for token counts and latencies, e.g. "1,5 s" in Polish; a language switch redraws all of them without a reload, template v111; `t(key, params)` falls back to English; static chrome and dynamic strings are in the catalogs). Owner comments render with markdown `breaks`, so single
  line breaks show; replies from the agent are unchanged. Pending and
  confirmed bubbles use the same `bubble()` path.
- Agent state (ADR 0049, separate from Send status): a landed owner comment
  shows `.agent-comment-state` ("agent received", "agent working",
  "answered", `data-comment-state`) from `comment.agent_state`. A comment
  with no `agent_state` shows nothing. The Send status label shows only while
  the comment is pending in the Outbox.
- A comment with Send status `sent` stays in the Outbox until it lands in
  `state.json`. After a reload it shows once, still as sent. The Outbox
  retries only the entries that are not `sent`.
- No time limit for `sent` (ADR 0017 amendment, template v102, replaces the stale
  state of v81): a `sent` entry of any age keeps the label "sent, waiting for the
  agent to read it" (`data-send-status="sent"`, text-amber-800, at least 4.5:1
  on white; only a `sending` bubble is dimmed with opacity-70) until it lands
  in `state.json`. It has no "retry" or "discard" button and no stale label;
  the hub already stored the comment. The send time is not stored.
- "retry now" and "copy text" on a failed pending comment carry the pending id in
  `data-pending-id`; the handlers read it from `this.dataset`, never from an
  interpolated `onclick` string (ADR 0051).
- Draft (ADR 0052, separate from the Outbox). The switch is `const SENSITIVE_MODE`, from the hub env var `INTERACTIVE_DOCS_SENSITIVE`, default on. The next bullets describe the sensitive mode first, then the mode off.
  - Sensitive mode: Draft and Outbox text stay in memory only and nothing is written to `localStorage` (owner decision 2026-12-06, template v62). `readContentJson()` and `writeContentJson()` (used only by Drafts and the Outbox) use `memoryStore`, while `readStoredJson()` and `writeStoredJson()` stay plain `localStorage` (change-viewed, auto-open, reply fold). `purgeStoredPersistence()` deletes the Draft and Outbox keys of the doc at page load.
  - Shared store (template v97, v129): when the doc runs in its iframe, `memoryStore` is the `Map` that the index page keeps under `window[SENSITIVE_MEMORY_STORE_NAME]`, reached through `window.parent`. The name comes from the shared script `_template/sensitive-memory-store-name.js`, loaded by the index page and the doc page. `parentMemoryStore()` accepts the parent store only when `get` and `set` are functions; otherwise (doc opened alone, cross-origin parent) the doc keeps its own `Map`. A thread switch keeps Drafts and Outbox entries; a reload of the whole page loses them.
  - Notes: `#sensitive-note` is a visible inline line "Sensitive mode: unsent text is not saved." in the second row of the sticky `#thread-bar`, after the purpose line (template v93; text from catalog key `sensitive.note`, pl and en; visible at every scroll position; the purpose line truncates first; full text in its tooltip). The Sensitive badge has a tooltip (`SENSITIVE_BADGE_HINT`: memory only, lost on reload or tab close; since template v97 a thread switch in the split pane keeps them).
  - Failed-send banner: "not sent yet; kept only in this tab and not saved ... Use copy text to keep it" when the mode is on (`UNSENT_NOTE_MEMORY_ONLY`); "not sent yet; saved in this browser, retrying automatically" when it is off (`UNSENT_NOTE_SAVED`).
  - Mode off: every keystroke in a comment box (`textarea[data-compose-for=<section id>]`) saves its text to `localStorage["<drafts.storage_key_prefix>:<doc slug>"]` as a map from section id to text, after `drafts.save_debounce_ms` (an empty box deletes its entry at once; `pagehide` and a hidden tab flush the pending save).
  - Restore: `restoreDrafts()` runs at the end of `render()` and fills each empty, unfocused box, except a box whose stored Draft equals (trimmed) an unsent Outbox entry of the same section: that text shows once, in the bubble (`isUnsentOutboxText()`, template v65). A Draft is deleted when the hub confirms its comment (`discardDraftIfSent()`) or when the box is cleared. A Draft has no Send status and never shows as a comment bubble.
- Keyboard: `Ctrl`/`Cmd`+`Enter` submits. No "edit last comment",
  no "jump to next unread", no navigation between comments.
- Responsiveness: comment submission does its optimistic local render
  before awaiting the `POST`, so typing feels instant; but the message
  isn't actually durable until that `fetch` resolves, and there's no
  retry/offline queue if it fails (no failure handling shown at all in
  `postCommentText()` — a failed POST leaves the pending echo stuck
  forever with no reconciliation until the user resubmits or reloads).

## 6. Rich/visual content rendering

- `renderMarkdown(text)` → `marked.parse()`, then `sanitizeHtml()` (DOMPurify
  allow-list, vendored in `_template/vendor/purify.min.js`, ADR 0051), with a custom `mdRenderer.code`
  override: a ` ```mermaid ` fenced block becomes `<pre class="mermaid">`
  (rendered by `renderMermaid()` via `mermaid.run()`, guarded by a
  `data-mermaid-done` attribute so a re-render doesn't double-convert an
  already-rendered diagram); any other fenced block gets plain
  `bg-slate-100`/`text-slate-800` styling.
- Strikethrough is off (template v101): `mdRenderer.del` renders `~~text~~` and `~text~` as literal tildes around the inline content (no `<del>`). Tables and task lists still render.
- `sanitizeHtml()` removes `<script>`, inline handlers, `javascript:` URLs
  and the `style` attribute from markdown output (comments, replies, notes,
  tasks, previews) and from the old-version preview (`scriptsAsText()` turns
  each `<script>` into the text `[script removed: ...]` first).
- A raw `<script>` embedded directly in a section's `.html` (not through
  markdown, and not sanitized: agent-owned content) executes via `runScripts()`, which replaces each `<script>` tag
  with a freshly created one on every re-render (browsers don't execute
  script tags set via `innerHTML` otherwise) — this is the mechanism behind
  "a live d3 chart embedded in a section." Two hard constraints this
  imposes on content authors (agents): a chart's container `id` must be
  unique **document-wide**, and its script must be an IIFE to avoid
  colliding on `const`/`let` names with another chart's script on the same
  page.
- `renderMarkdown()` falls back to escaped plain text if an unclosed
  `<script>/<style>/<textarea>/<title>` tag is detected in the parsed HTML
  (regex count of open vs. close tags) — a defensive measure against a
  casual mention of those tag names in prose silently swallowing the rest
  of a comment via the browser's raw-text parsing mode.
- Keyboard: n/a (rendering only, no interaction surface of its own).

## 7. History (past versions)

- `historyHtml(target)` reads `target.history[]` (`{html, ts, author?}`),
  plus the current html as the last version (ADR 0050), newest first,
  rendered inside a collapsed-by-default `<details>` that keeps its open
  state across the poll re-render. Each row shows version number, time and
  author, and has a checkbox. Two checked rows show a word-level version
  diff (`renderDiff`, `<ins>`/`<del>`); "compare with current" picks the
  current version as the second one.
- Trimmed note (ADR 0050): `historyTrimmedNoteHtml(target)` puts "Older versions
  may have been removed." (`data-history-trimmed-note`) above the diff area when
  `target.history.length` reaches `max_entries`. `loadHistoryLimit()` reads the limit once per page
  load from `GET /api/history?section_id=`; 0 (unlimited) never shows the note.
- Thread search (ADR 0050): the `#thread-search-input` box (`/` focuses,
  `Esc` clears) calls `GET /api/history?q=`, lists matches by kind
  (section, history, comment, reply) and opens the match: a history hit opens
  the details and marks the version row, a comment or reply hit scrolls to
  its `data-entry-id`.
  Below 768 px the box is at least `--touch-target-phone` (44 px) high; wider layouts are unchanged.
- `stripScripts()` removes `<script>` tags from a historical snapshot
  before it's ever placed in the DOM, specifically so a dead chart script
  from an old version can't re-draw into a live section's same-id
  container.
- Change marker (ADR 0055): `changeMarkerHtml(section)` puts a `.change-marker`
  button ("updated Xm ago", at least 24 px, the WCAG 2.5.8 target size) in the section title bar when a
  section or tab pane has history and an `html_ts` the user has not viewed;
  `tocChangeMarkerHtml()` puts a `.toc-change-marker` chip in the contents row.
  A click calls `viewChange()`: it stores `html_ts` in `localStorage`
  (`interactive-doc-change-viewed:<slug>`), opens a collapsed section, shows
  `changeDiffHtml()` (the word diff from the last history entry to the current
  html, with a "Close changes" button) and moves focus to that button. A
  missing or wrong-shaped stored value counts as a first visit. Colours come from
  `--change-marker-*` custom properties.
  Below xl the `#toc-select` dropdown appends " (updated)" to the option of a changed
  section (`TOC_SELECT_UPDATED_SUFFIX`). The diff header wraps (`flex-wrap`) so
  "Close changes" drops to a second line when the box is narrow. The diff keeps a
  space at block boundaries (`BLOCK_TEXT_SELECTOR` in `htmlToText()`), so paragraphs
  do not fuse into one word.
- Evidence text colour: quote and inert (non-link) evidence share the custom property
  `--evidence-text-fg` (#475569, above 4.5:1 on the reply background).
- Narrow-width column layout: a column's min-width floor is set inline as
  `min(<floor>, 100%)` (`COLUMN_WIDTH_SPEC`), so when the visible columns row is
  narrower than the floor (about 375 px phones) the column fits the row instead of
  being clipped by the row's horizontal scroll. Wider screens are unchanged.
- Read-only — no restore/revert control exists anywhere in the UI (matches
  PRD §4.2.4's explicit "not a rollback feature").
- Keyboard: none.

## 8. Status tracking (discussion / implementation / awaiting-input)

- `statusBadge()`/`statusBadges()` render from two fixed enums:
  `DISCUSSION_STATUS` (`agreed`/`pushback`/`rejected`) and
  `IMPLEMENTATION_STATUS` (`not_started`/`queued`/`in_progress`/
  `finished`), read straight from `target.discussion_status` /
  `target.implementation_status`. Both are agent-set only — no UI control
  anywhere in `doc.html` lets the owner set either directly (consistent
  with PRD framing).
- `implementationMeta(target)` renders an optional `{Agent, Task,
  Verification, Report}` block from `target.agent_id/task/verification/
  report` — each field independently optional, only the block's whole
  `<dl>` is hidden if all four are empty.
- `awaiting_user_input: {active, note}` (ADR 0033) can live on **any**
  target (section/item/tab pane, not section-only like tags) —
  `pickMostRecentImplementationStatus()`/`pickAwaitingUserInput()` both
  walk every descendant target (`collectDescendantTargets()`) and pick the
  one with the most recent reply timestamp when more than one target under
  a section has a value set, since the top-level section itself very
  rarely carries the field directly in practice.
- Owner-clearable: `clearAwaitingUserInput(targetId)` optimistically nulls
  it locally then `POST /api/awaiting/clear {doc, section_id}` — the only
  one of the status fields the browser can write at all.
- Keyboard: none (the "×" clear control next to the ToC dot is a `<span
  onclick>`, deliberately not a `<button>`/`<a>` to avoid nesting
  interactive elements inside the ToC entry's own `<a>` — meaning it is
  not natively focusable/keyboard-activatable today).

## 9. Tags

- `SUGGESTED_TAGS = ["done","in-progress","waiting-for-reply"]`,
  `TAG_COLORS` map; `tagChips()`/`tagColor()` render `section.tags[]`
  (section-level only — never on items/tabs, unlike the two status
  fields above).
- Each tag in the section header is escaped with `escapeHtml()` in `tagChips()`
  and carries `data-tag-chip`, so a tag is always shown as text (ADR 0051).
- A chip is `max-w-full break-all` (no `whitespace-nowrap`): a very long tag
  wraps inside the section card, stays fully visible and does not widen the card.
- The `+tag` button carries `max-md:inline-flex max-md:items-center max-md:justify-center`
  with `max-md:min-h-[var(--touch-target-phone)]` and `max-md:min-w-[var(--touch-target-phone)]`:
  below 768 px it is at least 44x44 px (Touch target principle, template v80); from 768 px up it
  keeps the 28x16 px size.
- The `+tag` button text is `text-slate-600` (at least 4.5:1 on white; Contrast principle, template v88); hover is `indigo-600`.
- Contrast principle, template v100: the "+ new action" button, the "✎edit" control and the "Click to add a comment" hint (`.default-section-hint`) are `text-slate-600`; the tag popover input placeholder is `placeholder:text-slate-500`. Each is at least 4.5:1 on white.
- Editor: `tagEditorHtml()` is a small absolutely-positioned popover (template v122: from 768 px up one row, 384 px wide, beside its `+tag` button and centred on the button row, to the right or to the left when it would leave the viewport, so it never covers the `+tag` button of the next section)
  (`<form id="tag-editor-<id>">`, toggled by `toggleTagEditor()`, which first closes every other open
  tag editor, so at most one is open; template v99; below 768 px it
  is `max-md:fixed` with `left-2 right-2`, so it stays inside the viewport; template v121: `positionTagEditor()` sets `--tag-popover-top` on open, scroll and resize, so it sits 4 px under its `+tag` button, or above it when it would not fit, and keeps 8 px from the viewport edges; template v128: it also stays 4 px below the bottom of the sticky `#thread-bar` and `#pinned-note`, through `stickyBarsBottom()`) with one
  comma-separated `<input list="tag-suggestions">` (the `<datalist>` lives
  once in the page body, shared by every section's editor).
- Optimistic echo: `pendingTags` (keyed by section id, not persisted),
  shown via `tagChipsOrPending()` with a "zapisywanie…" amber label;
  `submitTags()` generates a client UUID sent as the request's `id`, and
  `purgeConfirmedTags()` drops the pending entry once
  `section.tags_request_id` in a later poll echoes that same id back
  (server only *queues* the edit — see CONTEXT.md's "Tag" definition — the
  actual write happens agent-side).
- Keyboard: comma-separated free text in a single input, native Enter
  submits the small form. Esc closes an open editor and returns focus to its
  `+tag` button, found by the button's `data-tag-editor-for="<section id>"` (template v123), not by DOM order; a click outside the editor closes it too (`closeOpenTagEditors()`,
  template v86). Cancel and the `+tag` button still toggle it. No other
  tag-specific shortcuts (autocomplete chip removal, etc.).

## 10. Actions (quick-reply buttons)

- `actionsHtml(targetId)` renders one button per entry in `lastActions`
  (fetched via `GET /api/actions?doc=`, refreshed every `poll()` tick, plus
  once immediately after this browser's own add/promote/edit via
  `refreshActions()`). Each entry: `{id, label, text, scope}` where scope
  is `"template"|"group"|"doc"` (server-computed merge precedence,
  doc > group > template — this file never hardcodes template defaults
  itself).
- Clicking a button calls `triggerAction()` → `postCommentText()` — the
  **exact same function and optimistic-echo path** a hand-typed comment
  uses, just with the action's canned `text`.
- **Removed in rework:** promotion (`scope==="doc"` action showing a
  "↑promote" link, `promoteAction()` → `POST /api/actions/promote`) is
  dropped — actions become globally available by default, no promote step.
  See CONTEXT.md's "Promote (an action)" entry for the retired mechanism and
  `agents/prd.md` §4.2.7 for the new global-by-default behavior.
- Every action, regardless of scope, shows an "✎edit" link
  (`editAction()`), which always writes a new doc-scoped override (never
  mutates the shared template/group original).
- `actionFormHtml()` is one inline form shared by both "new" and "edit"
  flows, gated by module-level `openActionForm = {targetId, action|null}`
  (at most one open across the whole doc at a time); includes a live
  markdown preview (`updateActionPreview()`, reuses `renderMarkdown()`) as
  the label/text textarea is typed into.
- `closeActionForm(targetId, confirmIfDirty)` only prompts a
  `confirm("Discard unsaved changes?")` if the live field values actually
  differ from the form's `data-orig-label`/`data-orig-text` attributes —
  untouched fields close silently.
- Keyboard: none beyond native form Enter-to-submit on the label field; no
  shortcut to trigger a specific action by key.

## 11. Unread tracking

- Server-computed: `state._unread_reply_ids` (a response-only array,
  recomputed and cleared by the very act of calling `GET /api/state` — see
  ADR 0018). Client just mirrors it into the `unreadReplyIds` `Set` each
  poll and renders a "NEW" badge (`bubble()`) / dot (`tocDotHtml()`) while
  an id is still in that set.
- No durable/local idea of "read" exists client-side — reload the page (or
  reopen the thread) after the *next* poll and the badge is gone for good,
  even if the owner never actually looked at that reply. This is explained
  as deliberate in this file's own comments ("once you've loaded this
  page, you've already seen whatever's here"), but is worth flagging
  explicitly for the rework since it means a background tab / an iframe
  the owner never scrolled to can still silently mark things read.
- Home page's dot indicator: `d.has_unread` from `GET /api/docs`, a
  separate boolean the server computes per doc, not derived from this
  page's own `unreadReplyIds`.
- **Confirmed rework requirement** (`agents/prd.md` §4.2.8): the unread
  badge must clear only when the owner focuses that specific section's
  comment-box textarea — not merely by the page being polled or opened
  (today's behavior, described above). This moves "read" tracking from
  doc-level (today, calling `GET /api/state` itself clears everything) to
  section-level, and needs a new client→server signal keyed to a focus
  event — a real implementation cost, not just a wording change from
  today's near-zero-cost "loading the page clears it" semantics.
- Keyboard: none.

## 12. Page stability while the owner is mid-interaction

### 12.1 Collapse/expand persistence

- `localStorage` key: `interactive-doc-collapse:<DOC_SLUG>` (`COLLAPSE_KEY`),
  shape `{[collapseId]: {collapsed: bool, seen: string}}`. `seen` is the
  `data-content-key` the owner last saw: `contentKeyOf(s)`, a `hashOf()` of the
  section's `html`, reply ids, `items` and `tabs` only (never of DOM, so render
  noise cannot change it).
- `applyCollapse(container)`: the stored `collapsed` always wins. When `seen`
  differs from the section's `data-content-key` and the section is collapsed, the
  `.collapse-updated-dot` (role `img`, in the summary) shows and the section stays
  collapsed; with the "Auto-open on new reply" preference on, it opens and `seen`
  is saved. Opening a section clears the dot. A `toggle` event only saves when
  `el.open` differs from `el.__appliedOpen`, so a programmatic restore never
  overwrites the state. A missing `seen` (state saved before v58) counts as seen.
  `commitLiveCollapseIn(container)` runs before a section's html is replaced
  (poll re-render in `renderSectionsInto()`, `selectSectionTab()`): it saves every
  live `open` that differs from `__appliedOpen`, because a summary click flips
  `open` at once but its `toggle` event is queued, so a re-render in between would
  otherwise rebuild the section from the stale stored state and drop the click.
- `#collapse-controls` (in `#new-section-panel`, right of the new-section links), native buttons, `initCollapseControls()`:
  `#collapse-all`, `#expand-all`, `#hide-outdated` call `setSectionsCollapsed()`,
  which saves the state of all affected sections in one write. Hide outdated
  collapses the Resolved sections: `resolvedSectionIds()` returns the ids of
  top-level sections whose `state.json` `resolved` is `true`
  (`isResolvableSection(s)`: not General/Artifacts/shared note/note card). No
  status or tag is read (ADR 0053).
  Each resolvable section has `button.resolve-toggle` (`resolveControlHtml()`, in
  the section summary after `+tag`; label Resolve or Unresolve; data attributes
  `data-section-id`, `data-resolved`; handler `setSectionResolved()` updates
  `lastState` at once and calls `PUT /api/section/resolved`; when the save fails it undoes the
  change and writes "<section title> was not saved. The section is as before." with
  `textContent` into `#resolve-save-error` (template v82), a `role="status"` box fixed to the bottom of the viewport (14 px, red on light red, no layout
  shift, `pointer-events-none`) so it is visible wherever the section is; since template v92 it holds a close button
  `button.resolve-save-error-dismiss` (24x24 px, 44x44 px at 768 px and below, the only part that takes clicks) and goes away after 8 s; the next
  click clears it too). A Resolved section also shows
  `[data-resolved-chip]` ("Resolved"). Hit area: 24x24 px minimum, 44x44 px at 768 px and below.
  `#auto-open-on-reply` stores `true`/`false` in `localStorage` key
  `coop.collapse.autoOpenOnReply`. This key is global (all threads share it, like
  `coop.toc.collapsed`), unlike the per-doc collapse and reply-fold keys.
  Collapse all and Hide outdated keep each section's `seen`, so an updated dot
  survives them; Expand all marks the sections seen. Every `localStorage` reader accepts only the
  expected shape (object for collapse state, array of strings for folded ids,
  `true` for auto-open) and falls back to empty otherwise.
- ToC click when the page cannot scroll further (everything collapsed):
  `scrollToSection()` sets `requestedSectionId`; `findCurrentSectionId()` returns it
  while it is visible and the page cannot scroll further. Wheel, touch and key
  input clear it.
- Reply fold: `toggleReplyFold(button)` on the `.reply-fold-toggle` button in each
  saved comment/reply header; folded ids are kept in `localStorage` key
  `interactive-doc-reply-fold:<DOC_SLUG>` (JSON array) and add `.reply-folded` to
  the bubble, which hides `.reply-body`. Not part of `datumKey()`.
- Keyboard: the controls and fold buttons are native buttons (Tab, Enter, Space);
  summaries toggle with Enter/Space natively.

### 12.2 In-progress draft protection across a poll-driven re-render

- `datumKey(d)` — the cache key each section wrapper's keyed-join compares
  against — folds in far more than the section's own JSON: the current
  `unreadReplyIds` set, all of `pendingComments`, this section's
  `pendingTags` entry, all of `lastActions`, which action-form (if any) is
  open for this target, whether this note/shared-note is mid-edit, the
  live shared-note/proposal state, etc. Any of these changing forces a
  rebuild of that one section only; nothing changing means the DOM is left
  completely alone across a poll tick.
- `captureFieldValues(container)` / `restoreFieldValues(container, map)`
  run around every `innerHTML` rebuild that *does* happen, generically over
  every `textarea, input[type=text]` (keyed by a structural
  tag+child-index path, not an id) plus the subthread form's hidden
  `parent_comment_id` and its open/hidden state — this is what lets a
  comment box or an action-form's in-progress text (or an open-but-
  unsubmitted subthread anchor) survive an unrelated re-render or even a
  drag-triggered column move.
- One field is explicitly exempted from this capture: a `data-live-bound`
  textarea (today, only the shared-note editor) is captured only while
  actually focused — otherwise an idle shared-note box would permanently
  mask an external edit (another tab, or an agent's proposal) by always
  restoring its own stale pre-rebuild value. This is a deliberate,
  narrowly-scoped exception the file's own comments flag as the fix for a
  real bug (v32), later found still insufficient on its own and
  superseded by draft-tracking (§14's `sharedNoteDraftText`, v45) for the
  shared note specifically.
- Keyboard: n/a (this is a re-render-safety mechanism, not an interaction).

## 13. Private notes (ADR 0034)

- Backed by its own `<doc>/notes.json`, fetched via `GET /api/notes?doc=`
  on its own 15s poll (`pollNotes()`), fully independent of `state.json`/
  `poll()` — **structurally invisible to any agent**: no `/api/state`,
  `/api/comment`, or `/api/reply` call ever touches a note.
- Rendered as a pseudo-section (`noteToPseudoSection()`: `{id:
  "note:"+note.id, __note: note}`) that flows through the exact same
  column/board/drag pipeline a real section does (`boardItems()` =
  `currentSections(state).concat(notes)`), sharing `layoutState`'s
  `assignment`/`order` keyed by the `"note:"`-prefixed pseudo id — no
  separate layout storage for notes. The only visible difference is a
  "Private note" badge; it never gets a comment thread, unread badge, or
  ToC entry (filtered out of `renderToc()` and out of `currentSections()`-
  based walks by construction).
- Note Edit, Delete and Save carry the note id in an escaped `data-note-id`
  attribute and read it from `this.dataset`; the drag handle comes from
  `dragHandleHtml()` (ADR 0051).
- CRUD: `submitNewNote()` → `POST /api/notes`; `editNote()`/
  `submitNoteEdit()` → `PUT /api/notes/<id>`; `deleteNote()` → `DELETE
  /api/notes/<id>` (with a native `confirm()`). No optimistic placeholder
  needed for create/edit since the server resolves synchronously (no agent
  round-trip to wait on), unlike a comment.
- While a note's edit form is open (`openNoteEditId`), `pollNotes()`
  still updates `notesState` in the background but skips the DOM
  re-render, so an in-flight poll can't clobber an unsaved edit — unless
  that exact note was deleted elsewhere, in which case edit state is
  cleared and the list falls back to the normal (non-edit) card.
- Keyboard: none beyond the generic textarea-attachment paste/drop (§15);
  no `Ctrl+Enter` submit wired on the note edit form specifically (only
  comment/subthread/new-section forms have that).

## 14. Shared note (ADR 0036, propose/diff flow ADR 0041)

- One per doc, opted into by a reserved top-level section id
  (`SHARED_NOTE_SECTION_ID = "notatka-wspolna"`) — `sectionHtml()`
  special-cases this id to render `sharedNoteSectionHtml()` instead of the
  normal comment-thread section. Created via a dedicated idempotent
  `POST /api/shared-note/section` (the generic "+ Add a new section" flow
  can't produce this exact id since it slugifies arbitrary titles).
- View mode renders `state.shared_note.text` as markdown; edit mode
  (`sharedNoteEditMode`, a single module-level flag — there's only ever
  one shared note per doc, unlike per-note `openNoteEditId`) is a
  `data-live-bound="true"` textarea saved via `PUT /api/shared-note
  {doc, text}` (`submitSharedNote()`), which returns no echo — "Last
  saved" is optimistically approximated client-side with `new
  Date().toISOString()` until the next poll's real `updated_ts` lands.
- Agent-proposed rewrite: `state.pending_shared_note_proposal =
  {text, proposed_ts}` (absent/null when no sidecar file exists
  server-side). `poll()` auto-opens edit mode for a proposal it hasn't
  already auto-opened (`sharedNoteAutoOpenedProposalTs`) or that the owner
  just dismissed (`sharedNoteDismissedProposalTs`) — tracked separately so
  the same proposal doesn't reopen every 2.5s tick, but a later distinct
  proposal still does.
- Pinned note (template v56): `#pinned-note`, a sticky bar above the page
  header, filled by `renderPinnedNote()` on every `render()`. Collapsed it
  shows the first line of `state.shared_note.text`; `togglePinnedNote()`
  (`pinnedNoteExpanded`) expands it to the full markdown. While
  `state.pending_shared_note_proposal` exists it shows a "Proposal pending -
  review" button (`reviewSharedNoteProposal()`) that collapses the bar, opens the
  edit form and scrolls to the section (the `html` `scroll-padding-top` keeps it below the
  bars). The expanded note
  is capped by `--pinned-note-max-height` (40vh) and, below the Tailwind `lg`
  breakpoint, by `--pinned-note-narrow-max-height` (25vh). `renderPinnedNote()`
  restores focus to `[data-pinned-note-toggle]` after it rebuilds the bar, so
  Enter and Space toggle repeatedly. Hidden when the note is empty and no proposal exists.
  Template v57: the bar sticks at `--thread-bar-height`, below `#thread-bar`;
  `syncPinnedNoteHeight()` keeps `--pinned-note-height` equal to its height (0 when
  hidden), and `--sticky-clearance` (thread bar + pinned note + `--thread-bar-gap`) is the
  `html` `scroll-padding-top`.
  The scroll-spy line itself uses max(thread bar bottom, pinned note bottom).
- Diff view: `sharedNoteDiffHtml()` reuses `diffOps()` (the version diff of
  ADR 0050) on word and whitespace tokens, with the same `<ins>`/`<del>`
  "+"/"-" markers; the box (`.shared-note-diff-box`) grows to 60vh, then
  scrolls. jsdiff is no longer loaded. A toggle
  (`sharedNoteProposalViewMode`: `"diff"|"preview"`) to a plain
  `renderMarkdown()` preview instead.
- Draft isolation (v45 fix, the most recent change in this file as of this
  writing): `sharedNoteDraftText`/`sharedNoteDraftProposalTs` hold the
  textarea's actual content independently of `lastState` once editing is
  open — **never** recomputed from server state while open, only ever
  updated by the textarea's own `oninput`. A different/newer proposal
  arriving mid-edit surfaces as a separate non-destructive banner
  (`loadNewSharedNoteProposal()`) the owner must click to pull in, instead
  of silently overwriting the draft — this replaced an earlier (buggy)
  design that re-derived the textarea's content from `lastState` on every
  render and relied solely on "is this field focused" to avoid clobbering
  it, which broke the moment focus moved (e.g. clicking the diff/preview
  toggle) while a draft was unsaved.
- Not covered by image-attachment support (§15) — explicitly out of scope
  per that feature's own "everywhere a human composes a comment/note/
  section" framing, which the direct-edit shared-note box isn't.
- Keyboard: none beyond the generic `autoGrowTextarea()` auto-resize on
  input (also used by private notes).

## 15. Image attachments (ADR 0037/0040)

- Every human-composed textarea carries `data-attachable="true"` plus a
  shared `attachControlHtml()` snippet (📎 file-input fallback + an inline
  per-form error slot) — comment forms, subthread forms, the new-section
  form, both private-note forms. (Shared note is explicitly excluded, see
  §14.)
- Three input paths converge on one `uploadAttachment(file)` →
  `POST /api/attachment` (multipart `doc` + `file`) call:
  1. Drag & drop — wired **once**, via `document`-level delegated
     `dragover`/`drop` listeners checking
     `event.target.closest("textarea[data-attachable]")`, not per-element
     listeners (these forms are rebuilt by innerHTML/d3 joins constantly,
     so per-element wiring would need re-attaching on every render).
  2. Paste — same delegation pattern on `document`'s `paste` event,
     filtering `clipboardData.items` to `kind==="file" &&
     type.startsWith("image/")`.
  3. The `<input type=file accept="image/*">` fallback, wired inline via
     `onchange` (`handleAttachmentPick()`) since it's a fresh stable
     element each render.
- On success, `insertTextAtCursor()` splices `![](/<url>)` into the
  textarea at the caret (leading `/` added only in the client-side
  markdown, to make the browser's own `<img src>` resolution absolute from
  hub root — the value actually stored in `state.json`/`comments.jsonl` is
  left relative, since the agent's own Read-tool workflow depends on that).
- Multi-file drop/paste uploads sequentially (`for...of`, awaited), not in
  parallel, so images land in a stable, deterministic order — this also
  means a slow upload of image N blocks images N+1..end from starting, a
  responsiveness cost on a slow connection for a multi-image paste.
- Non-image files are rejected client-side first (`showAttachError()`,
  "only image uploads are supported") before ever reaching the network.
- Keyboard: none beyond the implicit paste shortcut (`Ctrl`/`Cmd`+`V`),
  which is standard browser behavior intercepted by the `paste` listener,
  not an app-defined shortcut.

## 16. Live agent metrics widget (ADR 0027/0031/0032/0042)

- `GET /api/metrics?doc=` → `renderTocMetrics()` into `#toc-metrics`
  (sits directly under `#toc` inside `#toc-panel`, so it's subject to the
  same `xl:flex`-only visibility as the ToC — see §4.5's responsiveness
  note, which applies here too).
- Per agent: ack/final reply latency (`formatLatencyMs()`), total token
  usage (`formatTokens()`), an error-count warning badge if any metrics-
  collection errors exist for that agent, and a small inline SVG
  sparkline (`renderCacheCreationSparkline()`, hand-drawn via d3's
  `scaleLinear`/`line()` — not a chart library/component, ~15 lines of
  direct SVG path construction) of per-minute cache-creation token usage
  over a trailing 1-hour window, fetched per-agent from
  `GET /api/metrics/cache-creation-series?doc=&agent_id=`.
- Polled independently on its own 5-minute cadence specifically because
  the backend's `collect_metrics.py` cron only updates that often — polling
  faster would be wasted requests. A transient fetch failure leaves the
  widget showing stale data rather than blanking it (no error state shown
  to the owner).
- An empty `points: []` from the cache-creation-series endpoint is treated
  as "no data yet," not a failure — rendered as muted "no data"/"no cache
  writes" text.
- Keyboard: none (read-only display).

## 17. Tasks widget

- `GET /api/tasks?doc=` → `renderTasksWidget()` into `#toc-tasks` (also
  inside `#toc-panel`, same `xl`-only visibility caveat).
- Each task: `{id, name, status, source_doc, created_ts, updated_ts}`,
  status one of `new|in-progress|review|done` (`TASK_STATUS` map).
  `taskStatusCountsHtml()` computes the "N new · N in-progress · ..."
  summary client-side from the polled list — no separate count endpoint.
- The task row and its "✓ done" button carry the task id in an escaped
  `data-task-id` attribute; the handler reads it from `this.dataset` (ADR 0051).
- "✓ done" button (`completeTask(id)`) shown on anything not already
  `done`; removes the row optimistically before the
  `POST /api/tasks/<id>/complete {doc}` resolves — a failed POST
  self-corrects on the *next* 5s `pollTasks()` cycle rather than an
  explicit rollback.
- Polled independently at a fixed 5s, unrelated to the 2.5s state poll or
  the 5-minute metrics poll.
- Keyboard: none.

## 18. Listener display on the doc page itself

- `#doc-listeners` (just under `#status` in the header) is set from
  `state.listeners[]` by `renderListeners()` on every `render()` call (ADR 0011, 0056).
  Each **Listener** is a `.doc-listener` mark plus a sibling `button.stop-listener`
  (aria-label "Stop agent <agent_id>", glyph x). The button posts the same
  `POST /api/listeners/clear` as the home x, for this thread and that agent, and is
  disabled until the call ends. The list is the same for every **Listener**; with none,
  `.no-listeners` says "no agent watches this thread". Texts: catalog keys
  `listeners.label`, `listeners.none`, `listeners.stop`, `listeners.silent_item`, `listeners.stopped`, `listeners.stop_failed`, `listeners.stop_all`, `listeners.more_hint` (en, pl).
  The result is announced in the visually hidden `#listener-status` (`role="status"`).
  Focus: if the stop button had focus when clicked, it moves to another stop button (or the
  search box) after a stop, and returns to the same button after a failed stop.
  At 768 px and below the button is at least 44 px high and wide.
  Template v116: `#thread-bar-stop-listeners` in the sticky `#thread-bar` shows the stop glyph and the
  **Listener** count, is hidden while none listens, and stops every **Listener** of the thread through the
  same call (aria-label "Stop agent <agent_id>" for one, "Stop all N agents" for several: catalog keys
  `listeners.stop`, `listeners.stop_all`, en and pl). At 768 px and below it is at least 44 px high and wide;
  it is disabled while a stop call runs; after the last stop focus moves to the search box.
  Template v124: a failed stop (a non-2xx answer or a network error) also shows the `listeners.stop_failed` text in the
  dismissable `#resolve-save-error` message, so sighted users see it as well as the status region.
  Template v125: `#doc-listeners-more` (under the capped list) shows `listeners.more_hint` ("Agents: N. Scroll the list to see all.",
  en and pl) while the list holds more entries than fit; it is rechecked after every render and on window resize and is hidden otherwise.
  Template v126: a stopped **Listener** stays hidden when a `GET /api/state` response requested before the clear call returned still lists it
  (`dropStoppedListeners()`); a response requested after the clear is trusted, so an agent that registers again shows at the next poll.
  Template v131: the hand-over stop button also remembers the stop (`rememberStoppedListener()`) and `poll()` ignores a state response older
  than one already applied, so an older slow response cannot show the stopped agent again.
  A failed hand-over stop (a non-2xx answer or a network error) keeps the agent and shows `listeners.stop_failed` in `#resolve-save-error`, like the list stop.
  Template v132: the `#resolve-save-error` message is dismissed by its close button or by Escape; both move focus to the
  Resolve toggle of the section that failed (`dismissResolveSaveError()`). The auto-dismiss timer stops while the message
  is hovered or has focus, and restarts for the full time when both end. Escape is ignored when the event was already
  handled or comes from an input, textarea or editable element. `render()` gives focus back to the Resolve toggle of a
  section when a poll rebuilt the section while its toggle had focus.
- A silent agent (ADR 0049) shows grey as "<agent> - silent for N min"
  (`data-silent="true"`); an in-progress mark shows "agent silent for N min"
  (`.agent-silent-status`) when every listener is silent. A new heartbeat
  restores both on the next poll. `index.html` uses the same texts.
- Keyboard: the stop buttons are in the tab order; Enter or Space stops the agent.

## 18b. Agent instructions (ADR 0056)

- `#agent-instructions` (under the toolbar panel) holds a toggle button
  `#agent-instructions-toggle` (`aria-expanded`, `aria-controls`) and a hidden
  panel `#agent-instructions-panel`. Opening the panel loads
  `GET /api/agent-instructions`; the panel keeps unsaved edits when closed and
  re-opened.
- The panel is built with DOM nodes and `textContent` (no HTML from a variant
  reaches `innerHTML`). It lists variants (`button[data-variant-id]`, the
  active one carries `[data-active-badge]`), and edits the selected variant:
  name, text and one textarea per hook event (`[data-hook-event]`).
- Buttons: New variant, Make active, Delete, Save. Save sends the whole list
  with `PUT /api/agent-instructions`; an empty name is refused in the page
  with a message. `#agent-instructions-status` (`role="status"`) shows
  Unsaved / Saved / Save failed.
- With two or more variants, two selects (`select[data-compare]`) pick
  variant A and B; `#agent-instructions-diff` shows their **Version diff**
  (`sharedNoteDiffHtml()`: text plus hook texts).
- Size limits come from `limits` in the `GET /api/agent-instructions` answer
  (`config.yaml`, section `agent_instructions`). The name input, the text
  textarea and the hook textareas get `maxlength` from `max_name_length`,
  `max_text_length` and `max_hook_text_length`; an attribute is set only when
  the limit is a number. `#instr-new` is disabled when the list holds
  `max_variants` variants, and `#instr-limit-hint` (`instructions.limit_reached`)
  says why. The hint is a status region (`role="status"`), and `#instr-new`
  carries `aria-describedby="instr-limit-hint"` while it is disabled (template
  v133).
- Touch targets are at least 44 px at 768 px and below, 24 px above; the
  focus outline is 2 px indigo. All labels come from the `instructions.*`
  catalog keys (en, pl).

### Hand-over controls (ADR 0056)

- `#hand-over` (under `#doc-listeners`): `#start-fresh-agent` toggles `#onboarding-box`
  (`aria-expanded` follows it). The box holds the read-only `#onboarding-command`
  (filled from `GET /api/onboarding`), `#copy-onboarding` that copies it, `#copy-status`
  (`role=status`, shows "Copied" for 1.5 s after a copy) and a paste hint
  ("Paste this command into the new agent.", `handover.paste_hint`).
- `#hand-over-help` is a permanent one-line help text under the controls
  (`handover.help`): hand over asks the running agent to refresh the shared note, review
  the proposal, then stop that agent; start fresh agent gives a command for the new agent.
- `#hand-over-actions` holds the action buttons; `#hand-over-status` (`role=status`) is
  hidden when `state.hand_over` is empty. Otherwise it shows an icon (`aria-hidden`) and
  the text, with `data-hand-over-state` and a tint:
  - `pending`: hourglass icon, sky tint (left border, background and text).
  - `done`: check mark icon, emerald tint. Text asks for a note review when a note
    proposal is pending, else says no proposal is pending.
  - `timed_out`: warning icon, amber tint, "Hand-over from X timed out: no answer."
- Other listeners (every live listener that is not the `hand_over` agent) get one button:
  - no hand-over open, or the open one is not pending: `[data-hand-over-start]`
    ("Hand over from X", `POST /api/hand-over`);
  - a hand-over is pending for another agent: `[data-hand-over-stop]` ("Stop X");
  - the listener is silent: `[data-hand-over-stop]` only ("Skip hand-over and stop X").
  A stop button clears the listener through `POST /api/listeners/clear`.
- The listener of the open hand-over gets buttons by state:
  - `pending`: `[data-hand-over-stop]` "Skip note and stop X" with a two-click confirm.
    The first click arms it (label "Stop X now? Click again to confirm", keyboard focus
    stays on the button); a second click stops the agent. It disarms by itself after 5 s, and at once on a click elsewhere, focus moving to another
    control (the language switcher excepted) or Escape; a rebuilt hand-over button keeps keyboard focus.
    The armed button has class `hand-over-armed` and `data-armed="true"` (red border and
    red text, #b91c1c, 6.5:1 on white), and its label is also written to the sr-only
    `#hand-over-armed-status` (`role=status`); the region is written only when its text changes and is emptied when it disarms.
  - `done` with a pending note proposal: `[data-hand-over-review]` (opens the proposal
    diff) and `[data-hand-over-stop]` "Skip note and stop X" (no confirm).
  - `done` without a proposal (note accepted or none): `[data-hand-over-stop]` "Stop X".
  - `timed_out`: `[data-hand-over-start]` "Hand over again from X" and
    `[data-hand-over-stop]` "Stop X".
- Buttons are at least 44 px high at 768 px and below; text is in the catalog (`handover.*`, en and pl).
- Two stop controls, one action. `[data-hand-over-stop]` (hand-over row) and `button.stop-listener` (Listener list, section 18) both
  carry `data-agent`, post `POST /api/listeners/clear` with `{doc, agent_id}` and are at least 44 px high at 768 px and below. They differ on purpose:
  - Selector: `[data-hand-over-stop]` belongs to the hand-over flow and has `data-hand-over-start` and `data-hand-over-review` siblings;
    `button.stop-listener` is the plain stop of the Listener list. The selectors stay separate so a test can tell the flows apart.
  - Label and style: `[data-hand-over-stop]` is a text button ("Stop X", "Skip note and stop X", "Skip hand-over and stop X") styled as the other
    hand-over buttons, because it ends a hand-over and may need the note skipped first; `button.stop-listener` is the compact x with the label
    "Stop agent X" in `aria-label`.
  - Confirm and failure: only `[data-hand-over-stop]` has the two-click confirm while a hand-over is pending; only `button.stop-listener` shows the
    failed-stop message (`#resolve-save-error`) and announces the result in `#listener-status`.

## 19. Doc group badge

- `#doc-group` pill in the header, set from `state.group` on every
  `render()` call, hidden entirely when a doc has no group. Purely
  display — no click-to-filter or click-to-navigate-to-group behavior
  exists here (that only exists on the home page's grouped list).

## 20. Cross-cutting responsiveness/latency summary

Concrete things that would behave badly, or simply not adapt, over a slow
or high-latency (e.g. SSH-tunneled) connection, gathered from the sections
above:

- **No push mechanism anywhere** (ADR 0002) — every piece of "live" UI is a
  fixed-interval poll; the floor on "how fast can the owner see an agent's
  change" is whichever poll governs that data (2.5s state, 5s tasks, 15s
  notes, 5min metrics).
- **Four to five independent poll loops run per open doc tab** (§3) with no
  shared scheduler/backoff — a flaky connection multiplies into many
  overlapping in-flight requests rather than fewer, prioritized ones.
- **Full iframe reload on every thread switch** (§1.2) — no cached/warm
  doc view, no shared app shell between threads; CDN scripts (Tailwind,
  d3, marked, mermaid — §3) are refetched/reparsed by the browser
  cache at best, re-executed at minimum, on every single switch.
- **No retry/offline queue** for a failed comment/tag/note/task POST
  (§5, §9, §13, §17) beyond the next natural poll reconciling it — a
  genuinely failed write (not just slow) can leave an optimistic echo
  stuck indefinitely with no visible error.
- **Fixed-width, non-reflowing layout at multiple levels**: home page's
  `w-96` left pane (§1.1), doc page's body (fills the width beside the contents panel; prose blocks capped at `--reading-line-max`, 100ch; long section prose in two columns when its card is at least 1200 px wide) and column
  `min-width` floors that trigger horizontal scrolling rather than
  reflow (§4.4), and the ToC/metrics/tasks panel hidden entirely below the
  `xl` breakpoint (§4.5, §16, §17) — there is effectively no mobile/narrow-
  viewport experience today, only "wide desktop" and "degraded wide
  desktop."
- **Ephemeral, in-memory-only UI state** that does not survive a reload
  despite feeling like it should: active tab per section (§4.2), all
  pending-comment/pending-tag optimistic echoes (§5, §9), which action-form
  is open (§10) — a reload or iframe reopen (i.e. every thread switch from
  the home page, see §1.2) silently discards all of these.
