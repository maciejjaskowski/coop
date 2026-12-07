# UI review 1: collapse-leading-slashes-in-path-prefix-and-test-hostile-prefix

Commit 5396604. Verdict: APPROVED

## Method
- Real browser (Chrome channel; bundled chromium not installed) through the tests: `test_hostile_path_prefix.py` 6 passed, `test_favicon.py` 13 passed.
- Screenshots in `screenshots-ui1/`: landing, archive and a doc (`/screenshot-doc/doc.html`), with a `/` mount (`*-root-*`) and a `/prefix` mount (`*-prefix-*`), at 1440 and 375. Twelve files.
- The same script ran against a `git archive` of `upgrade` (baseline). All 12 PNGs are byte identical (`cmp`) to the baseline: no visual change.
- `PATH_PREFIX` printed `''` for the `/` mount and `/prefix` for the prefix mount on all three pages.

## Findings
1. (info) Pages are visually correct at both widths (landing list and empty pane at 1440; doc column stack at 375; archive list). No layout shift, no console-visible change.
2. (info) The harness logged 404s for `/api/state?doc=screenshot-doc` on the doc page. They are the same on the `upgrade` baseline and come from the harness (a doc with no state yet, and the unclosed pages of my script), not from this change.
3. (nit) Widths 1280 and 768 were not shot; the change touches no CSS or markup, and the 1440/375 images are byte identical to the baseline.

No principle in `agents/REVIEW_UI.md` is affected (no markup, style or interaction change; hostile-prefix behaviour only removes a cross-origin load).
