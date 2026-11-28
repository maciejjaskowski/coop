# Documentation/code conformance fixes — implementation plan

This plan was produced from two audit passes on the `missing` interactive-doc thread, which compared `adr/*.md` and `agents/*.md` against the actual code (`server.py`, `_template/doc.html`, `index.html`, `archive.html`, `CONTEXT.md`, `SKILL.md`). See that thread for the full evidence and discussion; findings below are already verified and are not re-investigated here. Phases are ordered by risk/effort: mechanical doc/wording fixes first, then confirmed new-feature gaps, then already-tracked larger work.

## Phase 1 — mechanical doc/wording fixes (no ambiguity, no code behavior change)

- [x] Fix ~42 broken `adr/000N-....md` relative links in `agents/architecture.md`, `agents/prd.md`, and `agents/TESTING.md`. These docs live under `agents/` while ADRs live in `adr/` at repo root, so links written as `adr/...` 404; they must read `../adr/...`. Wrong claim: links as currently written throughout `agents/architecture.md`, `agents/prd.md`, `agents/TESTING.md`. Fix location: same three files, every `adr/000N-...` href.

- [x] Fix the pending-comment badge text in `agents/prd.md:106-108`, which quotes literal English "sent, waiting to be read." The real UI string is Polish. Wrong claim: `agents/prd.md:106-108`. Fix location: `agents/prd.md:106-108`, quote `_template/doc.html:227`'s actual string `wysłano, czeka na odczytanie`. (ADR 0017 already quotes this correctly per prior research — no change needed there.)

- [x] Fix the same wrong English quote in `CONTEXT.md:94-97`'s glossary entry for the pending-comment badge. Wrong claim: `CONTEXT.md:94-97`. Fix location: `CONTEXT.md:94-97`, cite `_template/doc.html:227`'s real string `wysłano, czeka na odczytanie`.

- [x] Tighten `agents/architecture.md`'s ADR-index entry for ADR 0014 so it says foreign/legacy replies are silently and completely skipped (never shown, never counted), not vaguely "handled gracefully." Wrong claim: `agents/architecture.md` ADR-0014 index line. Fix location: same line in `agents/architecture.md`; align wording with `adr/0014-*.md`'s actual behavior description.

- [x] Add to `adr/0016-actions-three-scope-merge.md` a note that "edit" (visible on every action) and "promote" (scope-restricted) affordances diverge in visibility — currently undocumented. Wrong claim: `adr/0016-actions-three-scope-merge.md` (silent on this divergence). Fix location: `adr/0016-actions-three-scope-merge.md`, add a short paragraph/bullet describing the edit-vs-promote visibility difference.

- [x] Tighten `adr/0010-section-ids-as-addressing-scheme.md`'s claim that "nothing enforces id quality, only uniqueness" to state explicitly that uniqueness itself is not code-enforced either — only SKILL.md-instructed manual dedup. Wrong claim: `adr/0010-section-ids-as-addressing-scheme.md` (current "only uniqueness" wording). Fix location: same file; cross-reference `SKILL.md`'s manual-dedup instruction.

- [x] Fix `server.py`'s module docstring claim that new-doc creation "copies `_template/{doc.html,state.json}`" — only `doc.html` is read from disk; the seed `state.json` is hardcoded inline in Python, making `_template/state.json` on disk dead/unused. Wrong claim: `server.py` module docstring (top of file). Fix location: `server.py` docstring text, plus `_create_doc` at `server.py:864-930` for cross-reference. **Decision point (default recommendation, owner's call):** delete the unused `_template/state.json` file rather than wire it up, since fixing the docstring alone resolves the inaccuracy; wiring it up is a larger, unrequested behavior change.

- [x] Add a one-line carve-out to `adr/0001-separate-state-json-from-doc-html.md`'s claim that state.json is "written only by Claude Code... never by the browser directly." The browser's "New thread" button triggers `POST /api/docs`, whose server-side `_create_doc` writes the initial state.json itself. Wrong claim: `adr/0001-separate-state-json-from-doc-html.md`. Fix location: same file; cite `server.py:864-930` (`_create_doc`) as the doc-creation exception.

- [x] Fix the inline comment at `_template/doc.html:592-598` wrongly claiming `/api/tags` is applied by the server and that the server announces a `"tags_changed"` control line. The server only ever queues a `"tag_request"` control line; the watching agent applies it and bumps version. The string `"tags_changed"` doesn't exist anywhere else in the codebase. Wrong claim: `_template/doc.html:592-598`. Fix location: same lines; align with `server.py:733-767` and `SKILL.md:158-164`.

- [x] Fix the inline comment at `_template/doc.html:925-927` that repeats the wrong attribution "`tags_request_id` (set by server.py...)" — it's actually set by the agent, not the server. Wrong claim: `_template/doc.html:925-927`. Fix location: same lines; align with `server.py:733-767` and `SKILL.md:158-164`.

- [x] Fix `CONTEXT.md:105-108`'s "Tag" glossary entry, which backwards-claims tags are "added/removed only by the owner (never the agent)." In reality the owner's POST only queues a request; the agent performs the actual write. Wrong claim: `CONTEXT.md:105-108`. Fix location: same lines; match the already-correct wording in `agents/prd.md:163` ("The human (or the agent)...").

- [x] Fix `CONTEXT.md:38-42`'s "Subthread" glossary entry, which describes subthreads as "attached to a specific message... scoped under that message," not matching the real nested-item mechanism. **Note:** per Phase 2 item 2 below, this is not a pure wording fix — the glossary should describe the new anchored model once that feature lands, so defer the final CONTEXT.md wording to Phase 2 item 2 rather than editing it twice.

- [x] Resolve the polling-interval mismatch: `agents/architecture.md:7` / ADR 0002 claims "Browser polls every 2.5s," true only for per-doc pages (`_template/doc.html:135`, `POLL_MS = 2500`); `index.html:179` and `archive.html:50` both poll at 3000ms. Wrong claim: `agents/architecture.md:7` and `adr/0002-*.md` (wherever the 2.5s figure is stated). Fix location: **default recommendation (owner's call):** correct the ADR/architecture wording to state the actual split (per-doc pages: 2.5s; home/archive pages: 3s) rather than changing `index.html:179`/`archive.html:50` behavior to match.

- [x] Add a caveat to `agents/architecture.md`'s ADR index entries for ADR 0020 (FastAPI) and ADR 0021 (Pydantic), both currently listed as "Accepted" with no caveat even though zero FastAPI/Pydantic imports exist anywhere in the codebase (confirmed via grep). Wrong claim: `agents/architecture.md` ADR-0020/0021 index lines. Fix location: same lines; add "(not yet implemented — see prd.md 5.3)," matching the disclosure already present in `agents/prd.md` section 5.3.

## Phase 2 — feature gaps the owner confirmed are real (new functionality)

- [x] **Home-page work-status counts.** Implement a new counts row on `index.html` for the fixed work-status axis (not_started/queued/in_progress/finished, described in `agents/prd.md` 4.2.5), analogous to the existing free-text tag-counts row (`agents/prd.md` 4.2.6, already implemented). Gap location: `index.html` (no work-status counts UI exists today) and the docs-listing endpoint in `server.py` (no work-status counts computation exists; add it alongside the existing tag-count logic). Once implemented, update `agents/prd.md` 4.1.2 to describe both counts rows (tag counts and work-status counts).

- [x] **Message-anchored subthreads.** Add a visible backlink/inline indicator showing which specific comment/message a subthread was spawned from, instead of the subthread living as an anchorless sibling nested item. Gap location: new item-creation code path for subthreads (see `_template/doc.html:445` and the `submitNewSubthread()` flow, plus corresponding server-side comment-handling code) needs a new field, e.g. `spawned_from_comment_id`, recorded at creation time; `itemHtml()` in `_template/doc.html` needs a rendered backlink/indicator using that field. Once implemented, update `CONTEXT.md:38-42`'s "Subthread" glossary entry (see Phase 1 item 11) and `agents/prd.md` 4.2.1 to describe the anchored model, rather than leaving them describing the old unanchored behavior.

## Phase 3 — already-tracked, larger work (sequence after Phases 1 and 2)

- [x] FastAPI/Pydantic migration per `adr/0020-*.md` and `adr/0021-*.md` — implemented. Cross-reference: `agents/prd.md` 5.3 and `agents/architecture.md`'s ADR-0020/0021 index lines.

- [ ] Build the actual test suite described in `agents/TESTING.md` — in progress: 29 tests passing across `tests/`, plus `pytest.ini`, `requirements-dev.txt`, `.pre-commit-config.yaml`, and `scripts/check_test_speed.py`/`scripts/check_adr_test_coverage.py` (16/24 Accepted ADRs currently referenced by a test). Still open: whether to add thin tests for ADR 0009/0010, and the ADR-coverage precommit check is still warning-only, not blocking. Cross-reference: `agents/TESTING.md` (full test plan).

- [x] Implement the ADR 0024 observability Stop hook — implemented and review-swept. Cross-reference: `adr/0024-*.md` for the full design and implementation status.

## Status

Living checklist — update items in place (change `- [ ]` to `- [x]`) as they are completed. Last updated: 2026-11-23.
