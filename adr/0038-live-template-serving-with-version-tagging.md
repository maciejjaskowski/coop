# 0038. `doc.html` is served live from the shared template, tagged with `template_version` in `comments.jsonl`

Status: Accepted by human, Implemented. Supersedes 0007 ("Each doc keeps its
own copy of `doc.html`, not a shared runtime template") — 0007 is removed
from `adr/`; its text is preserved in `agents/architecture.md`'s index entry
and in git history.

## Context

0007 gave each doc its own private copy of the doc-rendering template, made
once at doc-creation time. 0007 itself already named the cost of that
choice: a fix or feature added to the template does not propagate to
existing docs automatically, leaving `SKILL.md` to describe existing docs as
"frozen snapshots" that need a human to notice, re-copy, and re-patch them by
hand, guided only by a version-marker comment at the top of the template.

That propagation problem has the exact shape [0022](0022-agent-bootstrap-via-api-instructions.md)
already solved for `SKILL.md`: one canonical file, read fresh on every
request, instead of a copy that can drift. `SKILL.md` never had this problem
because it was never copied in the first place. The doc-rendering template
had the problem only because 0007 chose to copy it.

## Decision

The doc-rendering template is never copied into a doc's own storage.
Creating a doc still establishes its own state storage, but no private copy
of the template. Requesting a doc's page reads the one shared template fresh
from disk on every request — the same proxy discipline [0022](0022-agent-bootstrap-via-api-instructions.md)
already uses for `SKILL.md` — and substitutes that doc's own slug and title
into the live content per request, instead of once at copy time. A doc that
doesn't exist still 404s the same way any other per-doc request for an
unknown doc already does.

Any copy of the template written into a doc's own storage under 0007's
regime is left in place: deliberately not deleted, as rollback safety. The
live template now takes priority for every doc, so such a copy is simply
never read again.

Serving the template live reintroduces a gap 0007 didn't have: because every
doc always sees the current template, a protocol-relevant template change
(a new field it understands, a new affordance, a rendering fix) can land
underneath a long-running agent session with nothing in that session's own
context prompting it to re-check. 0007's version marker existed for exactly
this kind of drift detection, just applied to a copy rather than a live
view. To preserve that signal without reintroducing a copy, every line
appended to a doc's comment stream — a comment, and each control-line
variant that flows through the same channel — carries `template_version`:
the integer recorded in the template's own header version-marker comment, as
of the moment the line is appended. An agent already watching that stream
sees this number rise and knows its understanding of the protocol may be
stale — the same trigger 0007's version marker gave a human doing a manual
re-copy, delivered in-band instead of requiring a manual diff between two
files.

The field is named `template_version`, deliberately distinct from `version`
— the whole-document counter [0003](0003-whole-doc-version-field.md) already
defines for something unrelated (a doc's own content/edit count). Reusing
that name for the template's own version would conflate two unrelated
counters that happen to live near each other.

A line appended under 0007's regime, predating this field, simply lacks it;
that history is not backfilled.

## Consequences

- One template serves every doc: a fix or feature added to it is live for
  every doc, old and new, on the very next page load — the propagation gap
  0007 explicitly accepted no longer exists.
- The template's header version-marker comment is no longer only a
  convention for a human doing a manual re-copy; it is parsed and
  load-bearing on every append to a doc's comment stream.
- An agent that only ever reacts to the newest line in a doc's comment
  stream, rather than scanning its full history, can still notice a template
  change, since `template_version` rides along on every line the stream
  carries, not only on a dedicated event.
- `SKILL.md`'s description of existing docs as "frozen snapshots" needing
  manual re-copy-and-patch no longer applies and should be read as
  historical.
- Any copy of the template left over from 0007's regime is inert: present on
  disk, for rollback safety, but never read by the hub again.
