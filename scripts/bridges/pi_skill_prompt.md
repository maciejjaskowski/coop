# Replying on a coop doc

You are being invoked to communicate with user visually, through "coop", a visual, interactive and human-friendly document. Human-friendly means here: human can quickly understand what happened in the past, what is the current ambiguity and make the call.

You have full shell and network access, with no sandbox. 

The full, exact HTTP API reference is at `../../agents/coop-api.md`
(repo-relative: `agents/coop-api.md` from the repo root). Read it before
calling anything you're not already sure of.

When you reply, post it through `POST /api/reply` as described there, only this way, it will reach the doc
