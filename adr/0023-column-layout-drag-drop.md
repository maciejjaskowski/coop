# 0023. Column layout and drag-and-drop reordering are client-side presentation state, kept out of `state.json`

Status: Accepted

## Context

The owner wanted a way to arrange a doc's top-level sections into side-by-side
columns, and to reorder sections (including moving them up/down within a
column) by dragging them, purely as a way of looking at a doc differently —
"as it pertains to the look only," not a change to what the doc says.

This was built once, directly in a per-doc copy
(`interactive-docs-data/layout/doc.html`, seeded for that doc with
"Artifacts" split into its own right-hand column), before being generalized
back into `_template/doc.html` so every doc gets it. The mechanism:

- A horizontal `#columns` container holds one `.column` element per column,
  flanked by `+` buttons (`add-column-left` / `add-column-right`) that prompt
  for a title and unshift/push a new column.
- Each section's rendered header carries a drag handle (`⠿`,
  `draggable="true"`, wired via `ondragstart`) using native HTML5
  drag-and-drop — no drag library.
- Dropping a section onto a column's `.column-sections` area compares the
  drop's `clientY` against the vertical midpoint of the other sections
  already in that column to work out an insertion index, then calls
  `moveSectionToColumn(sectionId, colId, index)`. There is no separate
  "move up" / "move down" action — reordering within a column and moving
  between columns are the same operation, since a column is just an ordered
  list of section ids.
- Columns can be collapsed to a narrow strip (`toggleColumnCollapse`) or
  removed (`removeColumn`, which reassigns that column's sections to a
  fallback column rather than deleting them).

## Decision

All of this — which columns exist, their titles and order, which section id
is assigned to which column, each column's manual reorder list, and
collapsed/expanded state — lives in exactly one place: the browser's
`localStorage`, under a per-doc key (`interactive-doc-layout:<DOC_SLUG>`,
mirroring the existing per-doc collapse-state key idiom). It is read on page
load (`loadLayoutState()`, falling back to a default single-column layout if
nothing is stored or parsing fails) and written back (`saveLayoutState()`) on
every column/assignment/order change. None of it is sent to the server, sent
through `/api/comment` or `/api/tags`, or written into `state.json` or
`comments.jsonl`.

This follows directly from [0001](0001-separate-state-json-from-doc-html.md):
`state.json` is the document's actual content, owned and written only by
Claude Code, and the browser is never allowed to write it directly — only
the comment/tag channel in [0006](0006-comments-jsonl-append-only-one-way.md)
lets the browser's own actions flow back out at all. Column layout fits
neither of those categories — it isn't content (the sections, their text,
and their order in the underlying doc are untouched) and it isn't a
comment/tag edit, so it gets a third bucket: purely local browser state that
never leaves `localStorage`. Consistently with
[0003](0003-whole-doc-version-field.md), where `version` is bumped by Claude
Code on every *content* write, dragging a section between columns or
reordering it within one never touches `version` either, because nothing
about the doc's actual content changed.

## Consequences

- Moving a section into a column, reordering it, adding/removing/collapsing
  a column, and renaming a column are all instant and fully client-side —
  no round trip to the server, no poll-loop interaction, no risk of
  colliding with a concurrent Claude Code write to `state.json`.
- Column layout is a personal viewing preference, not shared doc content: it
  does not survive opening the same doc in a different browser or a
  different machine, and it is invisible to Claude Code (it never appears in
  `state.json`, so an agent reading the doc's state has no way to know how
  the owner currently has it arranged, nor any need to).
- Because columns are reconstructed from `layoutState` and the doc's actual
  `sections` array on every render (`groupSectionsByColumn`), deleting a
  section from `state.json` or adding a new one plays correctly with
  existing layout state without any migration step: a never-before-seen
  section id simply falls back to the "main" column, and a since-removed
  id's leftover entries in `assignment`/`order` are harmless and ignored.
- `removeColumn` deliberately reassigns rather than discards: a section can
  never become orphaned (unassigned to any existing column) just because the
  owner removed the column it happened to be sitting in.
- If `localStorage` is unavailable (private browsing, quota exceeded), the
  feature degrades silently to "layout doesn't persist across reloads"
  rather than failing loudly — consistent with how the existing
  section-collapse state already handles the same failure mode.
- Because this never touches `state.json`, it needed no new server endpoint
  and no schema change under [0021](0021-pydantic-schema-validation.md) —
  the entire feature is contained in `doc.html`.
