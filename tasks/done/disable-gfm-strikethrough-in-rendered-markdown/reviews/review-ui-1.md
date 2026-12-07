# UI review 1: disable-gfm-strikethrough-in-rendered-markdown (commit b7db910)

Verdict: CHANGES REQUESTED

## Method
Real Chrome via Playwright, throwaway hub on a free port with a temp data dir. One doc with a comment, a reply, the shared note and a private note. Each held:
`plain ~~x~~ and ~x~ and **~~b~~** and `~~code~~` and `~x~` end ~~ lone`.
Widths 1440, 768, 375; languages en and pl (18 runs). Screenshots (reviewer scratch, not committed): /private/tmp/claude-503/shots/{reply,shared,note}-{en,pl}-{1440,768,375}.png.

## Measured results (all 18 runs identical)
- `del, s, strike` elements: 0. Elements with `line-through`: 0.
- Literal `~~x~~` and `~x~` visible in comment, reply, shared note, private note.
- `**~~b~~**` renders as bold `~~b~~` (strong text is `~~b~~`).
- Code spans keep `~~code~~` and `~x~`; a lone `~~` stays visible.
- Horizontal overflow: document 0 px; each of the four blocks 0 px.
- Console and page errors: none.
- Touch and contrast: the diff changes no class, size or colour; no change observed.

## Findings
1. (low, consistency) The plain-text preview helper still strips `~~`. `MARKDOWN_INLINE_MARKER` (`_template/doc.html` line 4373, used at line 4433) contains `~~`. The collapsed shared-note bar therefore shows `plain x and ~x~ and b ...`, while the expanded note and the comments show `~~x~~`. The same text shows tildes in one place and not in the other, so the "literal tildes" goal is only partly met. Fix: remove `~~` from that regex and add a test for the collapsed bar.
2. (info, not caused by this change) Code spans show visible backticks around `~~code~~` (prose typography adds them). The change did not cause this, so no action is needed here.
3. (info) Test `test_0051_strikethrough_disabled.py` does not cover the collapsed shared-note bar or the private note. Add the collapsed bar when finding 1 is fixed.
