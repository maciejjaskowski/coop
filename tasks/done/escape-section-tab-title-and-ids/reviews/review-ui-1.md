# UI review, round 1: escape-section-tab-title-and-ids

Reviewed commit: **1657181** (rework 4bc4ecc on top of d2f7286). Verdict: **APPROVED**.

Method: throwaway hub on port 8231 (temp data dir), serving a `git archive` of 1657181 (the worktree was changing while I worked, so I did not test the working tree). Chrome via Playwright, 1440 px and 375 px, hand-written steps. Hub stopped by PID.

## Seeded data
Doc with plain sections, a tabbed section (hostile tab titles and tab ids), a tabbed section with a hostile section id, a plain section with hostile id `x');window.__sid3=1;//` (with history, awaiting-input, change marker), hostile action id/label, a section with a hostile section title.

## Regression sweep (1440: 69/71 checks, 375: 65/67 - the 2 "failures" each are script artefacts, see below)
| Control | Result |
|---|---|
| Tab switch by mouse (4 tabs, 2 tabbed sections incl. hostile section id) | pass, one pane at a time, hostile titles literal text |
| Tab switch by keyboard (Enter, Space on focused tab) | pass |
| Comment send (button, Ctrl+Enter), hostile section id | pass; POST carries the exact id |
| Action trigger, new action form (open, save, cancel), edit, promote | pass; hostile action id preserved, label `Do <b>it</b>` literal |
| Action form typing and preview, hostile section id | pass (this was broken at d2f7286, see below) |
| History open, pick two versions, compare with current, hostile id | pass (also broken at d2f7286) |
| Change marker open, diff, close, marker clears; hostile id too | pass |
| Tag editor open/save/cancel, hostile id | pass; POST has exact section_id and tags |
| Awaiting-input clear in contents (1440) | pass; POST carries exact id |
| Contents link click (1440) and jump select (375), hostile id | pass, scrolls to section |
| Drag handles: dataTransfer carries exact id, drop reorders | pass (synthetic drop at both widths; real mouse drag on a fresh page at 1440 pass) |
| No window flags set, no dialogs from script, no page errors, no injected img/svg in columns | pass |

Script artefacts: (a) "real mouse drag" step inside the long sweep fails after the earlier synthetic drop moved the layout; the same real drag on a fresh page passes (`['beta-plain','general',...]`). (b) "no flags/dialogs" at the end saw only the app's own "Discard unsaved changes to this action?" confirm from cancelling a dirty form.

## UI test files (each run alone, `-m ui -rs`, against the 1657181 export)
All pass: test_0051_section_tab_titles_and_ids (5), test_0055_change_markers_and_reply_evidence (27), test_0050_history_search (9), test_0017_sent_comment_rendering (3), test_0017_persist_drafts (15), test_0017_offline_outbox (2), test_0036_0041_pinned_note_and_proposal_diff (8), test_0049_agent_liveness (3), test_0051_sanitized_markdown (10), test_0051_titles_in_doc_list_and_archive (2), test_auto_growing_comment_box (6), test_collapse_controls_and_persisted_state (35), test_contents_panel_layout (6), test_sticky_thread_header_and_toc_scroll_spy (42). No skips.

## Earlier finding at d2f7286 (fixed by rework)
At d2f7286 I reproduced script execution (`window.__sid3=1`) from a hostile section id via the history pick checkbox (`toggleHistoryPick('${id}')`) and via typing in the action form (`updateActionPreview('${targetId}')`), and raw `${s.title}` in section headers. At 1657181 all three are inert (checked above and `window.__stitle` stays unset).

## Hostile tag chip (follow-up, not a blocker)
With a tag `<img src=data:image/png;base64,broken onerror="window.__chip=1">` the section header shows a real injected `<img>` and the script runs (`window.__chip === 1` on load). `tagChipsOrPending`/`tagChips` still do not escape tags. The tag editor input value is escaped (a tag with `" onfocus=` stays inert). Screenshot: `screenshots/r1-1440-12-hostile-tag-chip.png`. This task's claims (tab titles, section/tab/target/action ids) hold; the tag chip sink is tracked separately. Please make sure that follow-up exists.

## Screenshots (screenshots/, prefix r1-)
`r1-1440-01-tabs-HOSTILE.png`, `r1-375-01-tabs-HOSTILE.png` (hostile tab titles as text), `r1-*-02-comment-hostile`, `r1-*-03-actions`, `r1-*-04-change-diff`, `r1-*-05-history-compare`, `r1-*-06-tags`, `r1-*-07-toc` / `07-toc-select`, `r1-*-08-after-drag`, `r1-*-09-history-pick-hostile`, `r1-*-10-action-preview-hostile`, `r1-*-11-hostile-title-and-tag-chip`, `r1-1440-12-hostile-tag-chip`.

## Layout notes
No new clipping at 375 or 1440 from long hostile tab titles (they wrap in the tab bar at 375, as before).
