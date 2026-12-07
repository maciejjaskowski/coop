# UI review 2: disable-gfm-strikethrough-in-rendered-markdown (fd271ac)

Verdict: APPROVED

## Findings
1. I viewed `screenshots/reply-tildes-en-375.png` (retaken): the collapsed `[data-pinned-note-line]` bar reads `keep ~~struck~~ and ~single~ ...` with ellipsis, no horizontal overflow. The reply below shows `~~bold~~` literal.
2. Not verified by me: pl-375 and en/pl-1440 screenshots (not opened), and no fresh browser run. Playwright was unavailable (see feature-2 finding 5). Only the bar string changed, not its CSS, so overflow risk is low.
3. Please run `tests/ui/test_0051_strikethrough_disabled.py` and `test_0051_sanitized_markdown.py` (one at a time) where Playwright exists before merge.
