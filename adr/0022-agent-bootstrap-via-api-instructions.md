# 0022. `GET /api/instructions` proxies `SKILL.md` live, rather than copying it in

Status: Accepted

## Context

A Claude Code agent needs to learn how to participate in this hub's
comment-reaction loop (`SKILL.md`'s protocol, already cited as settled canon
by [0003](0003-whole-doc-version-field.md), [0004](0004-two-write-comment-reply-protocol.md),
[0005](0005-single-shared-server-process.md), 0007,
[0010](0010-section-ids-as-addressing-scheme.md), [0011](0011-listener-registration-asymmetry.md),
and [0012](0012-tail-f-monitor-for-comment-watching.md)) before an owner can
rely on it. `SKILL.md` itself lives entirely outside this repo, at
`~/.claude/skills/interactive-doc/SKILL.md` — it is Claude Code's own
skill-matching mechanism, not this hub's code, that decides when to load it.

That gives an agent two distinct ways to find the protocol:

- **Implicitly, out-of-band**: Claude Code's own skill-matching surfaces
  `SKILL.md` on its own, based on its description, whenever a prompt looks
  like "build an interactive/annotatable doc." This path needs nothing from
  the hub at all — the agent never has to know the hub exists first.
- **In-band, via the hub itself**: an agent that is already talking to the
  hub's HTTP API (or a human who followed a link on `index.html`) but
  doesn't have the skill loaded needs a way to bootstrap into the same
  protocol without the owner explaining it by hand. This is the onboarding
  need `prd.md` section 4.3.2 ("Onboarding a new agent") describes: "A link
  on the home page lets a new agent that isn't already familiar with this
  way of working read the full set of conventions it needs to follow, so it
  can start participating correctly without the owner having to explain the
  system by hand each time."

Until now this was undocumented as an architecture decision: no ADR existed
for it, even though the ADRs above already treat `SKILL.md` step numbers as
settled fact.

## Decision

`server.py` exposes `GET /api/instructions`, which reads `SKILL.md` fresh
from disk (`CODE_DIR / "SKILL.md"`) on every request and returns its raw
content as `text/markdown`. Nothing is cached or copied into `server.py` —
the handler is a pure proxy, re-reading the file every time it's called, so
the hub's view of the protocol can never drift out of sync with the real
skill file. The same reasoning already governs `DEFAULT_ACTIONS` in
`server.py` ("the same way `SKILL.md` is proxied fresh from disk by
`/api/instructions` instead of being copied into the page").

`index.html` surfaces this in-band path as a plain link — "New agent? Get
protocol →" — pointed directly at `/api/instructions`, satisfying the
onboarding requirement in `prd.md` 4.3.2 without the Owner needing to paste
or explain anything by hand.

This is deliberately *not* a copy: the alternative of embedding or
duplicating `SKILL.md`'s content into `server.py` or into this repo was
rejected because it would create two sources of truth for the protocol —
one inside Claude Code's own skill system, one inside this hub — that would
need to be kept in sync by hand on every edit to either side.

## Consequences

- The real protocol lives in exactly one place, `SKILL.md`, whether an
  Agent discovers it implicitly (Claude Code's skill-matching) or in-band
  (`GET /api/instructions`) — both paths always see the same text, because
  the second path is a live read of the first path's source file, not a
  separate copy.
- This hub now has a runtime dependency on a file that lives entirely
  outside this repo's own version control (`~/.claude/skills/interactive-doc/SKILL.md`).
  If that file is missing, moved, or not installed, `/api/instructions`
  returns a 404 (`{"error": "SKILL.md not found"}`) rather than falling
  back to any bundled copy — there is no fallback by design, since a
  fallback would reintroduce the drift this decision avoids.
- An agent arriving purely through Claude Code's own skill-matching never
  needs to call `/api/instructions` at all; the endpoint only matters for
  the in-band bootstrap case `prd.md` 4.3.2 describes, and for a human
  who wants to read the protocol directly via the `index.html` link.
- Because the content is markdown served as-is, any formatting change made
  to `SKILL.md` for Claude Code's own skill-matching purposes is also what
  gets shown to a browser opening `/api/instructions` directly — the two
  audiences (an LLM loading a skill, a human or agent reading a web
  response) are not given separately tuned copies.
