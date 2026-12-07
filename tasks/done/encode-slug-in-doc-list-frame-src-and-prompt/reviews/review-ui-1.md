# UI review 1: encode-slug-in-doc-list-frame-src-and-prompt (commit 160a1ce)

Verdict: APPROVED

Method: throwaway hub on port 8391, temp data dir, real Chrome via Playwright at 1440, 1280, 768, 375 wide. Hub stopped by PID.

Findings
1. Normal slugs: clicking a thread opens `/live-review/doc.html` in the frame; the frame shows the real doc title. OK at all 4 widths (screenshots/normal-*.png).
2. Hostile slug (mocked GET /api/docs: `a b/c?x=1#y"><img src=x onerror=window.__pwn=1>`): frame src and frame pathname are `/a%20b%2Fc%3Fx%3D1%23y%22%3E%3Cimg%20src%3Dx%20onerror%3Dwindow.__pwn%3D1%3E/doc.html`. Single path segment, no breakout. `window.__pwn` stays unset; no `<img>` in the list. The slug shows as plain text in the card. OK at all 4 widths (screenshots/hostile-*.png).
3. Group prompt (mocked group `<img src=x onerror=window.__g=1>"&amp;`): the prompt text is `New thread title in "<img src=x onerror=window.__g=1>"&amp;":`. It is plain text, not escaped and not executed. `window.__g` unset. No `<img>` in the list. The group heading also shows as text (screenshots/group-hostile-*.png). Note: the server already sanitizes group names on create, so this was tested with a mocked list.
4. Layout: no horizontal overflow at 1440, 1280, 768.
5. Minor, pre-existing, not from this commit (diff is one JS line): at 375 px the page is 442 px wide (scrollWidth > viewport). The header row ("Interactive docs", badge, links) is crowded. Suggest a separate follow-up task.

Screenshots: tasks/review/encode-slug-in-doc-list-frame-src-and-prompt/screenshots/
