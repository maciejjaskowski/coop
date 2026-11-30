"""Bridge plugins (ADR 0044): make commenting on a coop doc behave like
typing directly into another CLI tool's own prompt. `base.py` is the
generic interface; each concrete bridge (so far, only `pi_rpc.py`) is its
own sibling module -- no plugin-loading framework, just an import.

Lives under scripts/, outside src/interactive_docs's tach-governed module
boundaries (ADR 0025), same precedent as scripts/metrics_common.py: a
bridge daemon is a standalone process that talks to the hub purely over its
existing HTTP API (GET /api/comments, POST /api/listen, /api/comment/land,
/api/reply, ...), never importing the hub's own package or touching
INTERACTIVE_DOCS_DATA directly.
"""
