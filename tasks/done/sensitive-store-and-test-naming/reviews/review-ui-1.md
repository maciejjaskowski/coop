# UI review 1 - batch sensitive-store-and-test-naming

Verdict: APPROVED

Scope: 1263fa9 (shared script `_template/sensitive-memory-store-name.js`, loaded by index.html and `_template/doc.html`; `parentMemoryStore` also checks `.set`) and 3addc38 (`tMarkup` -> `tHtmlParams`). Other commits are tests only.

## Tests run (one file at a time, `scripts/ui_review_env.sh run`)
- test_0052_sensitive_mode_thread_switch.py: 7 passed
- test_0052_sensitive_note_in_thread_bar.py: 21 passed
- test_0054_dynamic_strings.py: 29 passed (covers the tHtmlParams call sites)
- test_replace_document_write_in_page_script_loading.py: 4 passed

## Ad-hoc browser run (temporary test file, deleted afterwards; hub on ephemeral port, long title + long purpose line)
Matrix: sensitive on/off x en/pl x 1440/1280/768/375.
- 1440/1280/768 split pane: draft typed in thread A is empty in thread B and returns in A after switching back (isolated and survives); `SENSITIVE_MEMORY_STORE_NAME` defined in the index page and in the thread frame; no console errors, no page errors, no failed requests or 4xx; no horizontal overflow. 12/12 combinations OK.
- Standalone thread page `/<slug>/doc.html`: no errors, no 4xx, no overflow, thread bar height 56 px with a very long title and purpose line (title and purpose truncate with ellipsis).
- 375: index page with the thread list loads clean, no overflow, in all 4 combinations. The split-pane draft flow is not reachable at 375 (thread list layout), so the 375 thread bar is covered by the passing existing test (long purpose and long title at 375).
- Outbox survival across thread switch: covered by the passing thread_switch test (not repeated ad hoc).
- Polish text renders in the split pane (screenshot split-sens-pl-768.png); the sensitive note, shared-note bar and language switcher look as before.

Screenshots: `screenshots-ui1/` (20 files: split-*, index-*-375, thread-*-1440).

## Findings
1. (info, no action) Polish wording differs between the index badge ("Informacje wrazliwe") and the thread badge ("Informacje poufne"). It is not part of this diff and is not a regression.

No blocking or major findings. The shared script loads in both pages with no console errors and no failed requests.
