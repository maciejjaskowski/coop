# Feature review 1 - localize-shared-note-section-title (48c3f59)

Verdict: CHANGES REQUESTED

Criteria: (1) title follows UI language - met in the 6 listed places. (2) stored Polish title shown in chosen language - met. (3) test for en and pl - met (5 tests pass).
The client-side approach is acceptable (ADR 0054 allows it).

Findings
1. History search results still show the raw stored title. `searchMatchHtml` (_template/doc.html ~2770) prints `m.section_title` from the server (`history.py` `_candidates`: `target.title`), so in English a search hit for the shared note shows "Notatka wspólna". Fix: map by id in the client (`m.section_id === SHARED_NOTE_SECTION_ID`), and add a test.
2. The helper overrides any title of the section with id `notatka-wspolna`. I wrote "Moja notatka" into state.json: with language en the section and the contents list show "Shared note". A deliberate custom title is lost. Fix: localize only when the stored title equals the known Polish default (a named constant, e.g. SHARED_NOTE_DEFAULT_TITLE), else show the stored title; add a test. (No API in the repo renames a section today, so severity is moderate, but state.json is agent-writable.)
3. Thread bar is not covered by a test: mutant "thread bar uses section.title" survives (5 passed, twice). Add a test that scrolls to the shared note and checks `#thread-bar-section` in en and pl. Evidence links, select option and resolve error are also untested (not mutated).
4. Non-blocking: document/tab titles use the doc title, not the section title - nothing to change. Other raw `.title` uses are notes, tabs, non-shared sections (lines 3421/3433 run after the shared-note early return) - fine.
5. Non-blocking: template version 108 clash (merge agent renumbers).

Mutations (copy under $TMPDIR, each run twice)
- helper returns stored title: 3 failed / 2 passed, twice - killed.
- contents list uses s.title: 2 failed, twice - killed.
- thread bar uses section.title: 5 passed, twice - SURVIVES (finding 3).
- wrong catalog key: 4 failed, 1 passed - killed.
Backend 501, scripts 149, bridges 110, tach clean. Test file 5 passed.
