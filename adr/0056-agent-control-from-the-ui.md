# 0056. The owner controls the agent from the thread: stop, instructions, hand-over

Status: Accepted

Amends: [0011](0011-listener-registration-asymmetry.md) (a start action next to the clear action). Builds on [0022](0022-agent-bootstrap-via-api-instructions.md), [0036](0036-shared-note-agent-must-read.md), [0041](0041-shared-note-propose-sidecar-diff-review.md), [0044](0044-pi-rpc-bridge-redispatch.md) and [0049](0049-agent-heartbeat-and-per-comment-state.md). Context: **Listener**, **Control line**, **Agent state**, **Pinned note** in CONTEXT.md. Findings B-05, B-06, B-07.

## Context

The owner can clear a **Listener** only on the home page. The thread page has no stop control and no way to start a fresh **Agent**. The owner cannot change how the agent behaves from the app, and a change of agent loses what the old agent knew. Three user actions are needed: stop, instructions, hand-over. Each is a separate piece of work, but they share one rule on who owns what.

## Decision

- Stop. The thread page offers the same clear action as the home page. It uses the existing clear endpoint and the existing `stop_listening` **Control line**. No new endpoint.
- Agent instructions. The **Owner** writes them; the agent only reads them. They are stored per **Doc** as a list of variants, each with a name, a text and an active flag. Exactly one variant is active; zero variants means no extra instructions. They are stored beside the other doc data and are never part of the shared note.
- The agent reads the active text through the API, at start and after each change. A change appends a **Control line** so a watching agent knows to read again. The read of `SKILL.md` ([0022](0022-agent-bootstrap-via-api-instructions.md)) stays as it is: the instructions add to it and never replace it.
- Every agent runtime honours the active text: Claude Code agents and the pi-rpc bridge ([0044](0044-pi-rpc-bridge-redispatch.md)) read it by the same endpoint.
- Hand-over. The owner asks the old agent, with a **Control line**, to refresh the shared note as a proposal ([0041](0041-shared-note-propose-sidecar-diff-review.md)). The old **Listener** is stopped only after the owner accepts or skips the proposed note. The page shows the hand-over as pending, done or timed out. The "start fresh agent" action only shows a copyable onboarding command; the hub starts no process.
- A fresh agent gets everything through the API: shared note, active instructions, section content and replies. Nothing is passed outside the API.
- Amends [0011](0011-listener-registration-asymmetry.md): the agent still cannot add itself on the owner's behalf, and still cannot clear a listener. The new "start" action only gives the owner a command to run; the new agent registers itself as before.

## Consequences

- The owner now has a second place, next to the shared note, that shapes agent behaviour. The two must stay distinct: the note is facts about the work; instructions are rules for the agent.
- A hand-over depends on the old agent being live. A **Silent agent** cannot answer; the page must offer to skip the hand-over.
- Variants are per doc. A reusable library of variants across docs is not in scope.

## Owner answers

Owner answers, dated 2026-12-06. Accepted by the owner on 2026-12-06.

1. Scope of instructions. Instructions are stored per **Doc** for now. A per-**Group** store is not part of this decision.
2. Hooks. Any hooks (for example before reply, on comment, on stop) are in scope for in-app configuration.
3. Hand-over timeout. A hand-over may stay pending for 5 minutes. After that the page shows it as timed out. The 5-minute value is defined in one named constant. No other place holds the value.
4. Variant comparison. Variant A is chosen now: the owner compares variants only as a **Version diff**. Variant B (run both variants) is a possible future extension. It is not part of this decision.

## Amendment (Proposed)

Status: Proposed. A bridge that cannot produce the hand-over note signals the failure with a reply in the `general` section that names the reason, and still answers the request with no proposal. The page then shows the hand-over as done and the owner skips the missing proposal. A dedicated failed status is not part of this amendment.

## Amendment 2 (Proposed)

Status: Proposed. The hub offers a read route `GET /api/hand-over?doc=<slug>`. It answers `{"hand_over": <open request or null>}` for the bridge, so the bridge need not read the whole `GET /api/state`. The route has no side effect: it does not mark replies read. A missing doc is 400, a bad slug is 400 and an unknown doc is 404. The `POST /api/hand-over` and `POST /api/hand-over/answer` routes refuse a bad slug with 400 in the same way.
