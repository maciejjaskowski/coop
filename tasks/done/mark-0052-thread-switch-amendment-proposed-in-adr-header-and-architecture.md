---
ui_principle: No surprises
adr: [adr/0052-persist-drafts-in-local-storage.md]
findings: []
severity: low
---

# Mark the ADR 0052 thread-switch amendment as Proposed in the ADR header and architecture.md

## Problem
ADR 0052 header says `Accepted, Implemented` including the amendment, but the human has not accepted the thread-switch amendment (agent-written ADR text is Proposed). `agents/architecture.md` (line ~52) does not show the new Thread switch bullet as Proposed. Residual risk to note in the ADR: the parent `Map` holds the draft text for the whole index session.

## Evidence
Reviews of task keep-drafts-across-thread-switch-in-sensitive-mode (see `tasks/done/keep-drafts-across-thread-switch-in-sensitive-mode/reviews/`).

## Acceptance criteria
- [ ] The ADR 0052 header states that the thread-switch amendment is Proposed until the human accepts it.
- [ ] `agents/architecture.md` shows the Thread switch bullet as Proposed.
- [ ] The ADR names the residual risk: the parent `Map` keeps draft text until the index page is closed or reloaded.

## Test plan
- Read-only check of the three texts (ADR test coverage hook stays green).

## Notes
- Non-blocking follow-up from the batch 21 merge reviews.

## Implementation
- `adr/0052-persist-drafts-in-local-storage.md`: header states the Thread switch amendment is Proposed until the human accepts it; the Thread switch bullet names the residual risk (the parent `Map` keeps draft text until the index page is closed or reloaded).
- `agents/architecture.md`: the ADR 52 index entry marks the thread-switch amendment as Proposed.
- Tests: read-only check of the three texts; ADR/doc test files run (see commit).

## Review
- Round 1 (ae7fe8c): feature and code APPROVED (UI N/A, no markup). Non-blocking: unchecked acceptance boxes, architecture entry 52 comma splice, header wording could say "except the thread switch amendment". ADR 0052 stays Proposed for the amendment.
- Reports in `tasks/done/mark-0052-thread-switch-amendment-proposed-in-adr-header-and-architecture/reviews/`.
