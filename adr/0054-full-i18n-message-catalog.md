# 0054. The UI and the server render text through a message catalog

Status: Accepted (accepted by the product owner, 2026-12-06).

Context: **UI language** in CONTEXT.md. Replaces the "provisional key" note of the amendment in [0017](0017-optimistic-client-side-echo.md). Amends nothing that is Accepted.

## Context

UI strings are written in the code, with English and Polish mixed. The language is read for the comment time only. The product owner decided on 2026-12-06 that the product gets full i18n.

## Decision

- Every user-visible string of `_template/doc.html`, and of text that the server renders into a page, is a key in a message catalog. No literal string stays in the code.
- One catalog per language, with the same set of keys. English is the base. A key that is missing in a language falls back to English in plain words. A key missing in English is a defect that a test catches.
- The language is `localStorage["interactive-doc-lang"]`, then `navigator.language`, then English. The owner confirmed the key on 2026-12-06.
- The UI has a language switcher. It writes the key and redraws the page without a reload.
- Dates, times and numbers use the language through `Intl`, not through catalog strings.
- Free text that the owner or the agent writes (comments, replies, notes, section content) is never translated.
- The languages are `pl` and `en` only (decision of the product owner, delegated to the orchestrator, 2026-12-06).
- Plurals use the standard `Intl.PluralRules` (Polish categories `one`, `few`, `many`, `other`). There are no hand-written plural rules.
- A new language later needs a new message catalog, not a new mechanism.

## Consequences

- A new string needs a key in every catalog. A test fails when a catalog lacks one.
- The agent text in `SKILL.md` and the API are not translated.
- The work is large. After acceptance of this ADR it is split into smaller tasks (see `tasks/todo/full-i18n.md`).
- The starter section titles of a new doc are written in the language of the creator at creation time, and stay in that language when the UI language changes later.
- The hub reads the server catalogs once per process, so an edit of a catalog file needs a hub restart.
