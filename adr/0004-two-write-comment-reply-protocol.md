# 0004. Two-write protocol: comment lands fast, reply/edit follows separately

Status: Partially superseded by [0028](0028-agent-reply-via-api-endpoint.md) — write 2's
mechanism only, for reply text specifically (a direct file edit becomes
`POST /api/reply`); and by [0035](0035-comment-landing-via-api-endpoint.md) —
write 1's mechanism (a direct file edit becomes `POST /api/comment/land`);
the two-write shape itself (comment lands fast, reply/edit follows
separately) carries forward unchanged.

## Context

A comment should appear in its section promptly (within one poll cycle), but
deciding how to react to it — edit the section, or write a thoughtful reply —
can take Claude Code much longer than 2.5 seconds. If both steps happened in
one write, the owner would stare at an unchanged doc until the full reaction
was ready.

## Decision

Reacting to a comment (`SKILL.md` step 6) is always two separate writes to
`state.json`:

1. Append the comment itself to the target's `comments` array, bump
   `version` by 1, write `state.json` — *before* deciding how to react at
   all.
2. Decide how to react (edit `html` directly, or post a `replies` entry, or
   both), bump `version` by 1 again. Editing `html` is still a direct
   `state.json` write performed by the agent; posting a reply is a call to
   `POST /api/reply` ([0028](0028-agent-reply-via-api-endpoint.md)), which
   performs the `replies` append, `version` bump, and write itself.

The browser never needs to know this is two writes — it just sees `version`
advance twice, two poll cycles apart, and each poll re-renders whatever
changed.

## Consequences

- The owner sees their own comment land within ~2.5s regardless of how long
  Claude Code takes to actually respond — matches the "optimistic pending
  echo" UX the browser applies on its own side (see
  [0017](0017-optimistic-client-side-echo.md)).
- Costs one extra disk write and one extra `version` bump per comment
  reaction — negligible at this scale.
- If Claude Code crashes or is interrupted between write 1 and write 2, the
  comment is visible but permanently unanswered until an agent resumes
  watching that doc — there's no "pending reply" indicator distinguishing
  this from a comment nobody has looked at yet.
