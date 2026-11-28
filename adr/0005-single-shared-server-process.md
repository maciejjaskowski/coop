# 0005. One shared server process on one port serves every doc

Status: Accepted

## Context

The hub is meant to host many independent documents (design docs, PRDs, ADR
reviews) over the life of a project. Each could in principle be served by its
own process on its own port, which would give perfect isolation between docs.

## Decision

A single `server.py` process, bound to `127.0.0.1:7010`, serves every doc as
a subfolder: `<DATA_DIR>/<slug>/...`. Adding a new doc means adding a new
subdirectory under `DATA_DIR`, never starting a new server or picking a new
port (`start-hub.sh` is a no-op if the hub is already running, checked via
`hub.pid`). Code (the mechanism: `server.py`, `index.html`, `_template/`) and
data (`DATA_DIR`, defaulting to `CODE_DIR` but overridable via
`INTERACTIVE_DOCS_DATA`) are explicitly split so the mechanism half stays
publishable (e.g. open-sourceable) independent of any doc's actual content.

## Consequences

- One landing page (`index.html`, reading `GET /api/docs`) can list every doc
  that exists, across every group, without the user needing to remember
  ports or slugs.
- One `_write_lock` (a single `threading.Lock()`) serializes every write
  across every doc, not just within one doc — a write storm on one doc could
  in principle delay a write on a completely unrelated doc, though at
  single-user scale this is not a real bottleneck.
- A bug or crash in `server.py` takes down every doc's live view at once, not
  just one. `doc.html` still renders its last-known `state.json` from disk
  with the hub down, just without live polling or the ability to comment
  further (`SKILL.md`, "Shut down").
- A single `DATA_DIR` env var can redirect *all* doc content elsewhere at
  once (e.g. outside the repo), which would not be possible as cleanly with
  one process per doc each independently configured.
