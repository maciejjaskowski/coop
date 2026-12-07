# Review UI 1: i18n-catalog-mechanism (commit e13bd52)

Checked against `agents/REVIEW_UI.md`. No visible change expected.

## Method
Throwaway hub (random port, temp data dir; hubs 8161 and 8123 untouched) on a copy of the worktree with an identical `_template/doc.html` (`cmp` equal). Real Chromium, four contexts: `pl-PL` and `en-US`, each at 375 px and 1440 px. In each: open a new doc, send a comment, wait for status "sent", read the comment time, check console and page errors, check horizontal scroll.

## Results
| Context | Comment time | uiLanguage / catalogLanguage | `t('x.y')` | Console errors | Horizontal scroll |
|---|---|---|---|---|---|
| pl-PL 375 | 14:36 | pl-PL / pl | x.y | none | no |
| pl-PL 1440 | 14:36 | pl-PL / pl | x.y | none | no |
| en-US 375 | 14:36 | en-US / en | x.y | none | no |
| en-US 1440 | 14:36 | en-US / en | x.y | none | no |

- The comment time keeps its short form in both languages (`formatCommentTime` and `uiLanguage` are unchanged by the commit). Bubble layout, send status and the section chrome look as before. All chrome text is still the old literal text (nothing moved to a catalog).
- Screenshots: `screenshots/ui1-pl-PL-375.png`, `ui1-pl-PL-1440.png`, `ui1-en-US-375.png`, `ui1-en-US-1440.png`.
- Touch targets, view utilization and other principles: the commit changes no markup or style, so there is no new finding.

Verdict: APPROVED
