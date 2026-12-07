# Drafts are kept in localStorage per doc and section

Status: Accepted, Implemented, except the Thread switch amendment (Proposed) (accepted by the product owner, 2026-12-06), including the sensitive-mode amendment. The Thread switch amendment (2026-12-06) is Proposed until the human accepts it. The switch of sensitive mode is decided (2026-12-06, see Decision).

Extends [0017](0017-optimistic-client-side-echo.md). Context: **Draft** in CONTEXT.md.

## Context

Text typed in a comment box lived only in memory. A reload, a crash or a closed
tab erased it (finding C-04). The Outbox of ADR 0017 keeps only comments that
the user already sent.

## Decision

- Each comment box saves its text to `localStorage`, under one key per doc
  (`<drafts.storage_key_prefix>:<doc slug>`). The value maps section id to text.
- The save runs `drafts.save_debounce_ms` after the last keystroke. An empty
  box deletes its entry at once. `pagehide` and a hidden tab flush a pending save.
- After each render, every empty and unfocused comment box takes its stored text.
- A Draft is deleted when the box is cleared, and when the hub confirms the
  comment made from it (the same moment the box is cleared). The Draft is
  deleted only when its stored text, trimmed, equals the sent text. A Draft
  edited after Send, so that it differs, is kept. A pending save is cancelled
  only when the box is cleared or gone.
- A Draft is not an Outbox entry. It has a separate key, no Send status, and it
  never renders as a comment.
- **Sensitive mode (decision of the product owner, 2026-12-06):** while
  sensitive/private mode is on, Drafts and the Outbox are kept in memory only.
  Nothing is written to `localStorage`, and nothing is restored after a reload.
  Switching the mode on deletes the Drafts and Outbox entries already stored.
  When the mode is off, Drafts and the Outbox are persisted in `localStorage`
  as described above.
- **The switch (decision of the product owner, 2026-12-06):** sensitive mode is
  the hub-level env var `INTERACTIVE_DOCS_SENSITIVE`. `storage.py` reads it once
  at hub start (`os.environ.get("INTERACTIVE_DOCS_SENSITIVE", "1") != "0"`);
  the default is `1` (on); `0` turns it off. It is env only, not a `config.yaml`
  key. The hub puts it in each page as `{{SENSITIVE_MODE}}`, which becomes
  `const SENSITIVE_MODE` in `doc.html`. There is no per-doc, per-group or
  browser toggle. Drafts and the Outbox are memory-only when it is on, and
  `localStorage` when it is off.
- **Thread switch (amended 2026-12-06, task keep-drafts-across-thread-switch-in-sensitive-mode; Proposed):** in the
  split pane the in-memory store is kept in the index page (`window.sensitiveMemoryStore`), which the doc iframe
  reaches through `window.parent`. A thread switch keeps Drafts and Outbox entries; a reload of the whole page
  loses them. A doc opened alone keeps its own store. Nothing is written to `localStorage`.
  Residual risk: the parent `Map` keeps the draft text until the index page is closed or reloaded.
- The numbers live in the `drafts:` section of `config.yaml`; an env var
  `INTERACTIVE_DOCS_DRAFTS_<KEY>` overrides each key.

## Consequences

- Unsent text is stored in the browser in clear text, but only while sensitive
  mode is off. In sensitive mode it stays in memory and is lost on reload; so
  an offline comment in the Outbox is lost on reload too (accepted by the
  decision above).
- Because the default is ON, `localStorage` persistence happens only when the
  hub starts with `INTERACTIVE_DOCS_SENSITIVE=0`. This changes today's
  behaviour: Drafts persist always now. The owner may choose another default.
  The flag is read at hub start, so a change needs a hub restart; a page
  already open keeps the value it got.
- After a reload with an Outbox entry that is not sent yet, the text shows once,
  in the bubble (amended 2026-12-06, task fix-duplicate-text-after-reload-with-pending-outbox).
  Restore skips a stored Draft whose trimmed text equals an unsent Outbox entry
  of the same section. The Draft stays stored until the hub confirms the
  comment; a Draft typed after the failed send differs, so it is restored.
- Drafts of one browser profile are shared by all its tabs of one doc; the last
  writer wins.
