# UI review 1: escape-server-generated-ids-in-onclick

Reviewer: UI. Branch `task/escape-server-generated-ids-in-onclick`, HEAD 76fb67f. Baseline: `upgrade` (template v61). Branch is template v62.

## Verdict: APPROVED

No blocking findings. With normal ids the UI is pixel/box identical to baseline. With hostile ids all controls work and no script runs.

## Method
- Two throwaway hubs, temp `INTERACTIVE_DOCS_DATA`: branch on port 8302, baseline (`upgrade`) on 8303. Both stopped by PID. Hub 8161 untouched.
- Playwright (Chrome channel fallback), widths 1440, 1280, 768, 375. 1280 was added because the task widget (`#toc-tasks`) only shows from `xl` (1280 px).
- Per width and hub: a seeded note, a seeded task (status review), and a failed pending comment in the localStorage outbox (`/api/comment` aborted).
- Per run, in order: copy text, drag-handle `dragstart` payload, note Edit, Save, add new note through the UI, Delete, task done, retry now.
- Normal ids (`n_abc123`, `t_abc123`, `p_abc123`) on baseline and branch. Hostile ids (quote, paren, `<`, `>`, `';window.__pwn_x=1;('"><img src=x onerror=...`) on branch only.
- Script: `/private/tmp/claude-503/s/255347774213/scratchpad/rv/uirev.py`; raw results: `.../rv/results.json`.

## Results

### Normal ids, baseline vs branch (box + class metrics)
Compared: bounding boxes (x, y, w, h) and class strings of note card, note drag handle, Edit, Delete, task row, done button, retry now, copy text, plus the note edit form box.

| Width | Differences |
|---|---|
| 1440 | none |
| 1280 | none |
| 768 | none |
| 375 | none |

Behaviour is also equal: copy text puts `pending text` on the clipboard; Edit -> Save writes `Note edited` to `notes.json`; the add-note form creates `Added note`; Delete removes the note; task done sets `tasks.json` status `done` (1440 and 1280); retry now lands the comment in `comments.jsonl` and the bubble goes to sent. No page errors.

### Hostile ids, branch
- At every width the boxes are identical to branch-with-normal-ids (and so to baseline).
- All controls work: copy, edit, save, delete, retry, task done (1440, 1280). No `window.__pwn_*` flag, no `img[onerror]` in the DOM, no page errors.
- Drag handle payload at `dragstart` is the literal string `note:n');window.__pwn_n=1;('"><img ...`, i.e. the id travels as data. Baseline used an inline string for this.

### Principles
- No surprises: user actions give the same visible result as before (edit form shows full text, new note appears at once, pending bubble shows the text with retry and copy). Holds.
- At first glance: header, thread title, contents panel unchanged. Holds.
- No lost content: the pending text stays in the outbox until retry succeeds; copy text still gives the user a way out when the network is down. Holds.

## Findings (ranked)

1. Low, pre-existing, not caused by this task: the task widget with the done button is hidden below 1280 px (`#toc-panel` is `hidden xl:flex`). At 768 and 375 the user cannot mark a task done at all, on baseline and branch alike. Suggest a follow-up task if tasks should be reachable on small screens. Not a blocker.
2. Info: hostile ids are never rendered as visible text in this UI (ids are not shown), so "shows literal text" is only observable through the drag payload and DOM attributes, both literal. No issue.
3. Info: the hostile-id seed avoids `/` in ids (REST paths); documented by the implementer, agreed.

## Screenshots
`tasks/review/escape-server-generated-ids-in-onclick/screenshots/review-ui-<hub>-<width>-<n|h>-<initial|note-edit|after-add|final>.png`, hub is `baseline` or `branch`, `n` = normal ids, `h` = hostile ids. Example: `review-ui-branch-1440-h-initial.png` shows the failed pending bubble, retry now, copy text, the task row with done, and the note card with Edit and Delete.
