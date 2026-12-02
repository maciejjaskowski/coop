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
- Poll: plain `setInterval(load, 3000)` — 3s, independent of the doc page's
  2.5s.
- Keyboard: none (click-only: thread link, "+ Add thread" per group,
  "Archive" button, listener's "×" clear button).
- Responsiveness: left pane is a fixed `w-96` (24rem); doesn't reflow for
  narrow/mobile viewports. Every poll re-fetches and re-renders the entire
  list HTML (not incremental), so a large number of docs means a full
  string rebuild + innerHTML replace 3x/minute.

### 1.2 Split-pane selection & in-place doc loading ("one" view, ADR 0045)

- `selectDoc(slug, {pushState})` swaps `#doc-frame` (an `<iframe>`)'s `src`
  to `/${slug}/doc.html`, toggles `#right-empty` placeholder, and
  `history.pushState`s `?doc=<slug>` so the URL reflects the open thread.
  `popstate` listener reverses this for back/forward.
  `currentSlug` is read once from `?doc=` on load.
- Each thread-open is a **full iframe navigation** — the whole `doc.html`
  document (plus its CDN scripts: Tailwind, d3, marked, mermaid, jsdiff)
  reloads from scratch every time the owner switches threads, there is no
  persistent/cached doc view. On a slow connection this is the single
  biggest latency source when hopping between threads.
- `highlightSelected()` re-applies a selected-ring class to the matching
  `[data-thread-card]` after every list rebuild.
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

- `createDoc(title, group)` → `POST /api/docs {title, group?}`; on success
  calls `selectDoc()` + `load()`.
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

## 2. Archive page (`archive.html`)

- Single-purpose, much simpler than `index.html`: `load()` fetches
  `GET /api/docs?archived=1`, renders a flat (non-grouped) list via one
  `list.innerHTML = docs.map(...).join("")` template, shows a `group` pill
  per card if present.
- "Unarchive" button → `POST /api/docs/archive {doc, archived:false}` →
  `load()`. No optimistic update, same full-list-rebuild pattern as index.
- Poll: `setInterval(load, 3000)`, same cadence as the home page.
- No split-pane behavior, no iframe, no scroll restoration, no collapse —
  clicking a thread link navigates away to `/${slug}/doc.html` directly
  (leaves the archive page entirely, unlike index.html's in-place open).
- Keyboard: none. No responsiveness concerns beyond the generic full-list
  rebuild on every poll (list is expected to be small/rare).

## 3. Doc page (`_template/doc.html`) — shell & polling

- One shared Jinja-free template string (`{{DOC_TITLE}}`/`{{DOC_SLUG}}`
  placeholders filled server-side at request time per ADR 0038 — the file
  is served live, not copied per-doc). `DOC_SLUG` is a JS const used in
  every `fetch()` call and every `localStorage` key on this page.
- Four independent polling loops run concurrently on every open doc tab,
  each its own `setTimeout`/`setInterval` + `fetch`, no shared scheduler:
  - `poll()` — `POLL_MS = 2500`ms — `GET /api/state?doc=` +
    `GET /api/actions?doc=` (via `Promise.all`), drives nearly everything
    (§4–§11, §13).
  - `pollNotes()` — `NOTES_POLL_MS = 15000`ms — `GET /api/notes?doc=`
    (§13).
  - `pollMetrics()` — `METRICS_POLL_MS = 300000`ms (5 min) —
    `GET /api/metrics?doc=` + one `GET /api/metrics/cache-creation-series`
    per agent (§16).
  - `pollTasks()` — `TASKS_POLL_MS = 5000`ms — `GET /api/tasks?doc=`
    (§17).
  - Plus a clock-only `setInterval` (`TOC_CLOCK_MS = 30000`ms) that just
    re-renders the ToC's relative-time labels from already-fetched
    `lastState`, no network call.
- A failed `poll()` sets `#status` to "disconnected — retrying…" and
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
  `d3@7`, `marked` (latest, unpinned), `mermaid@10`, `diff@5`. All four are
  render-blocking for first paint; over a slow/high-latency connection this
  is the dominant first-load cost, independent of `/api/state`'s own
  latency. `marked` being fetched as unpinned "latest" is also a version-
  drift risk, called out in this file's own top-of-file comment (the
  renderer's code-token shape "differs across marked versions").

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
- Collapse/expand is a `<details data-collapse-id="<id>">` per
  section/item; see §12.1 for persistence.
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
- Keyboard: none (tab buttons are plain `<button onclick>`, no arrow-key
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
  - **Add column**: two always-visible buttons flanking the whole row
    (`#add-column-left`/`#add-column-right`) call `addColumn("left"|"right")`
    — `prompt()`s for a name, then unshifts/pushes the new column id into
    `layoutState.columns`. Deliberately two edge buttons rather than a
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

### 4.5 Table of contents (ToC)

- `renderToc(state, groups)` renders into `#toc`, built from the same
  `groups` (per-column section lists) `render()` just computed — so it
  always matches the current column layout, no separate state.
- Per entry (`tocEntryHtml`): a dot (unread and/or awaiting-user-input,
  `tocDotHtml()`), relative timestamp of the latest reply anywhere under
  that section (`sectionTocMeta()`/`relativeTimeLabel()` — "0h01" format
  under 24h, "`N`d" after), and a second line of tag/status chips
  (`tocEntryMetaHtml()`) when present.
- `relativeTimeLabel()` output is a point-in-time computation, kept fresh
  purely by the independent `TOC_CLOCK_MS` (30s) re-render — this is a
  local-only re-render, no network call.
- Visibility: `#toc-panel` is `hidden xl:flex` — **only shown at Tailwind's
  `xl` breakpoint and above**; a narrower window (including most laptop
  windows when not maximized, and anything mobile/tablet) never sees the
  ToC at all, with no alternate/collapsed presentation for smaller widths.
- Keyboard: none (click a ToC entry to `scrollToSection()`, which also
  force-opens the section if collapsed).

## 5. Commenting (comment box + thread)

- `commentBlock(target)` is shared verbatim by every target (section, tab
  pane, item at any depth) — one implementation, not duplicated per level.
- State read: `target.comments[]` (`{id, text, ts}`), `target.replies[]`
  (`{id, text, ts}`), merged and sorted **newest-first**
  (`.sort((a,b)=>(b.ts||"").localeCompare(a.ts||""))`) — chronological
  append order is preserved only in the underlying storage, not on screen.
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
- The hardcoded Polish "wysłano, czeka na odczytanie" string here, the tag
  editor's "zapisywanie…" (§9), and other ad-hoc EN/PL mixing throughout the
  UI chrome (e.g. "+ Dodaj notatkę" sitting next to "+ Add shared note") is
  exactly what `agents/prd.md`'s new i18n requirement (an extensible EN+PL
  translation layer for UI chrome) replaces.
- Keyboard: `Ctrl`/`Cmd`+`Enter` submits. No "edit last comment",
  no "jump to next unread", no navigation between comments.
- Responsiveness: comment submission does its optimistic local render
  before awaiting the `POST`, so typing feels instant; but the message
  isn't actually durable until that `fetch` resolves, and there's no
  retry/offline queue if it fails (no failure handling shown at all in
  `postCommentText()` — a failed POST leaves the pending echo stuck
  forever with no reconciliation until the user resubmits or reloads).

## 6. Rich/visual content rendering

- `renderMarkdown(text)` → `marked.parse()` with a custom `mdRenderer.code`
  override: a ` ```mermaid ` fenced block becomes `<pre class="mermaid">`
  (rendered by `renderMermaid()` via `mermaid.run()`, guarded by a
  `data-mermaid-done` attribute so a re-render doesn't double-convert an
  already-rendered diagram); any other fenced block gets plain
  `bg-slate-100`/`text-slate-800` styling.
- A raw `<script>` embedded directly in a section's `.html` (not through
  markdown) executes via `runScripts()`, which replaces each `<script>` tag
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

- `historyHtml(target)` reads `target.history[]` (`{html, ts}`, newest
  first via `.slice().reverse()`), rendered inside a collapsed-by-default
  `<details>`.
- `stripScripts()` removes `<script>` tags from a historical snapshot
  before it's ever placed in the DOM, specifically so a dead chart script
  from an old version can't re-draw into a live section's same-id
  container.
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
- Editor: `tagEditorHtml()` is a small absolutely-positioned popover
  (`<form id="tag-editor-<id>">`, toggled by `toggleTagEditor()`) with one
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
  submits the small form; no tag-specific shortcuts (autocomplete chip
  removal, etc.).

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
  shape `{[collapseId]: {collapsed: bool, hash: string}}` — `hash` is a
  cheap 32-bit rolling hash (`hashOf()`) of the `<details>` element's
  current `innerHTML`.
- `applyCollapse(container)`: if a section/item's content hash changed
  since last stored, it is force-opened (content changed, must be seen)
  regardless of the owner's last manual choice, and the new hash is saved;
  otherwise the owner's stored open/closed choice wins.
- Keyboard: none (native `<details>` toggle only).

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
- Diff view: `sharedNoteDiffHtml()` uses `Diff.diffLines()` (vendored
  jsdiff CDN), green/red line-level blocks, with a toggle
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
  `state.listeners[]` on every `render()` call — same data shape
  `index.html`'s doc cards already use, just read-only here: no "×" clear
  control on this page (that stays home-page-only by design, per this
  file's own v38 comment).
- Keyboard: none; no interaction at all, pure text.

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
  d3, marked, mermaid, jsdiff — §3) are refetched/reparsed by the browser
  cache at best, re-executed at minimum, on every single switch.
- **No retry/offline queue** for a failed comment/tag/note/task POST
  (§5, §9, §13, §17) beyond the next natural poll reconciling it — a
  genuinely failed write (not just slow) can leave an optimistic echo
  stuck indefinitely with no visible error.
- **Fixed-width, non-reflowing layout at multiple levels**: home page's
  `w-96` left pane (§1.1), doc page's `max-w-6xl` body and column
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
