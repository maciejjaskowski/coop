# 0010. Stable kebab-case section/item ids are the whole addressing scheme

Status: Accepted

## Context

A comment, a reply, a tag change, and a sub-thread/section-creation request
all need to unambiguously identify *what part of the document* they're about,
across arbitrarily nested `items`/`tabs`, and that identification must
survive the document being edited, reordered, or re-rendered.

## Decision

Every commentable target (a top-level section, a tab pane, or an item at any
nesting depth) has a stable, meaningful, kebab-case `id`
(`architecture-overview`, not `section-1` or a positional index). This `id`
is the *only* thing a comment (`section_id`) or a reply ever references — not
an array index, not a title match. Ids are a single flat namespace unique
*document-wide*, not just unique among siblings: creating a new sub-thread or
section requires de-duping its slugified id against every id anywhere in that
doc's `state.json`, recursively through every `items`/`tabs` nesting
(`SKILL.md` step 6), the same discipline `runScripts()` requires of d3 chart
container ids for the same document-wide-uniqueness reason.

## Consequences

- Reordering sections, or a section growing new items, never breaks an
  existing comment's addressing — ids are permanent once assigned, independent
  of position.
- The d3 `render()` join in `doc.html` keys directly off `d.id`, which is
  what lets an unrelated section's in-progress typing survive a poll tick
  (see [0003](0003-whole-doc-version-field.md)) — positional indices would not give
  this guarantee under insertion/deletion.
- Choosing a bad id (vague, or likely to collide, e.g. picked without
  checking existing ids first) is purely a discipline problem for whoever
  (human or Claude Code) creates a new section/item — nothing in the system
  enforces id quality. Uniqueness itself isn't code-enforced either: there's
  no server-side or client-side check rejecting a duplicate id, only the
  manual de-dup `SKILL.md` step 6 instructs Claude Code to perform before
  creating a new section/item.
