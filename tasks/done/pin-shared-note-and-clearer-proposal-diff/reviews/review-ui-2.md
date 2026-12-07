# UI review 2, commit 8f2a02f (template v55)

Result: APPROVED

Method: real Chrome (Playwright), throwaway hub on port 8192. Screenshots in /tmp/claude/pin-ui-review/ (v2-*.png). Scripts r3.py, r4.py there.

1. Heading cut-off (fixed). After "Proposal pending - review", the "Notatka wspolna" heading top is 118 px and the bar bottom is 40 px. The heading is the element under its own point (elementFromPoint). Checked at 1024, 1280, 1440, bar collapsed and bar expanded before the click. Review collapses the bar, so both cases give the same result.
2. Keyboard focus (fixed). Enter, Enter, Space, Space: expanded true/false/true/false, focus stays on the toggle each time, aria-expanded follows.
3. Narrow cap (fixed). Long note expanded: 180 px at 1024 (25vh), 288 px at 1280 (40vh). Both scroll inside (scrollHeight 3183).
4. Hostile note (inert). Note with img onerror, script and javascript: link renders as bold, italic, bare img src=x and an anchor without href. window.__pwn stays unset. No [onerror] attribute and no injected script in the proposal view.
5. Markdown. Pinned note renders strong and em. Proposal "Show preview" renders h1 and li and strong.
6. Suite. `pytest -m ui tests/ui -rs`: 41 passed, 0 skipped, 3 deselected.

Remaining notes (not blocking):
- Diff of a long note where lines were removed shows many strike-through lines. This is correct, only noisy.
