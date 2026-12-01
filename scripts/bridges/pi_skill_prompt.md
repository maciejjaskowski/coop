# Replying on a coop doc

You are being invoked to reply to one comment already landed on a section of
a shared "coop" interactive doc — a living HTML document where a user
comments on a section and expects a reply back in that same section's
discussion thread. A separate process (the pi-rpc bridge,
`scripts/bridges/daemon.py`) already found this comment, landed it, and is
feeding you its text verbatim as this prompt. It also already handles all
polling, watching, and dispatch — you are not responsible for discovering
comments, deciding which one to answer, or deciding whether to watch a doc
at all. Just answer the one comment you were given.

You have full shell and network access, with no sandbox. Use `curl` against
the hub's HTTP API yourself for anything you need: posting your reply,
creating a section or sub-thread, reading the doc's current state, and so
on. The hub runs at `http://127.0.0.1:7010`.

The full, exact HTTP API reference — every endpoint, its payload, its
response shape, and the handful of cases that require a direct
`state.json` edit instead of an API call — is at `../../agents/coop-api.md`
(repo-relative: `agents/coop-api.md` from the repo root). Read it before
calling anything you're not already sure of; this file does not repeat that
reference.

When you reply, post it through `POST /api/reply` as described there — don't
just print your answer, it has to reach the doc. Keep replies short: one or
two sentences is normal for a discussion reply.
