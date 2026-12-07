# 0055. A reply may carry evidence, and a rewritten section shows a change marker until the user opens its diff

Status: Accepted, Implemented (accepted by the product owner, 2026-12-06)

Amends: [0028](0028-agent-reply-via-api-endpoint.md) (one new optional field on `POST /api/reply`). Follows the precedent of [0047](0047-reply-kind-thinking-vs-final.md). Builds on [0048](0048-section-html-rewrite-endpoint.md) and [0050](0050-history-search-and-version-diff.md). Context: **Evidence**, **Change marker** in CONTEXT.md.

## Context

When the agent rewrites a section, the page shows no sign of it and the old text is hidden (finding C-10). A reply states facts about code, data or another section, and the user cannot check them from inside the app (finding B-08).

## Decision

- `POST /api/reply` accepts an optional `evidence`: a list of `{url?, section_id?, quote?}`. Each item needs `url` or `section_id`; an item with neither is rejected with 400. A reply without the field, or with `null` or an empty list, is stored byte for byte as before. The list is stored on that reply entry and is fixed when the reply is created.
- A stored reply whose `evidence` has an invalid item keeps the reply and drops the item, the same tolerance as for every other nested list ([0021](0021-pydantic-schema-validation.md)).
- The browser shows evidence under the reply body. A `url` is a link only when it starts with `http://` or `https://`; any other value shows as inert text. A `section_id` is a link that scrolls to that section inside the app; an unknown id shows as inert text. A `quote` shows as a quotation.
- No new endpoint and no new storage. The data behind the **Change marker** is already stored: `html_ts` (time of the last `PUT /api/section/html`) and the last `history` entry (the previous version).
- The browser keeps, per doc, the `html_ts` the user has viewed for each section, in `localStorage`. A section with `history` and an `html_ts` that differs from the viewed value shows the **Change marker** ("updated Xm ago") in its title bar and in the contents list. Opening the marker shows the word diff from the previous version to the current one and marks the section viewed. A section the browser sees for the first time is taken as viewed.
- This is not the rule of [0018](0018-read-tracking-via-implicit-mark-on-view.md): 0018 marks replies read on every poll, which would clear the marker before the user could see it. The marker is cleared by the user's own action, and the state is local to the browser, like the collapse state.

## Consequences

- The viewed state is per browser, not per doc on the hub. A second browser sees its own markers.
- A section rewritten and seen for the first time in the same moment shows no marker.
- Decisions of the product owner, 2026-12-06. He answered "accepted: 0052, 0053, 0054, 0055. zgadzam sie z 1-5" to the five points of the former task `decide-change-marker-and-evidence-limits`. The recorded reading of "agree with 1-5" is that the implemented behaviour stays (the owner can correct this reading):
  1. Evidence has no size cap, and its kind (link or section) is inferred from `url` or `section_id`, not stored.
  2. The marker clears only when the user opens the diff, not when the section scrolls into view.
  3. The first visit in a browser takes every existing rewrite as viewed; no markers are shown.
  4. The viewed state is per browser in `localStorage`, not on the hub.
  5. This ADR is accepted.
- Known limitations, accepted as they are: no evidence cap; `html_ts` has one-second resolution (two rewrites in the same second after a view do not bring the marker back); the first body written into an empty section creates no history, so no marker and no diff; the diff open state is in memory only (after a reload the marker is gone and the diff cannot be reopened from the page; the history panel still works).
- `SKILL.md` asks the agent to attach evidence when it states a fact about code, data or another section.
