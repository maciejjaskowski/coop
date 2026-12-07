# Feature review 1 (ff172b9): CHANGES REQUESTED
1. _template/doc.html discardDraftIfSent: clears the pending save timer before checking the draft equals the sent text; text typed during an in-flight send can be lost.
2. _template/doc.html storedDrafts/restoreDrafts: a non-object JSON value (for example null) throws inside render().
3. tests/ui/test_0017_persist_drafts.py: no tests for failed send then reload, nor for corrupted or unavailable localStorage.
ADR: add trimmed-equality sentence; sensitive-mode question should say what "skip" means and include the Outbox.
All 6 acceptance criteria met by code; hostile text safe (box.value only); UI suite not run (no playwright in venv).
