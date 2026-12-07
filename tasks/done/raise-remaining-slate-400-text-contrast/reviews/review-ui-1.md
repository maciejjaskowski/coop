# UI review 1 - raise-remaining-slate-400-text-contrast (a3b0acc)

Verdict: APPROVED

Method: throwaway hub on an ephemeral port, data dir under $TMPDIR, real Chrome/Chromium via playwright, 375/768/1440, en and pl, tag popover open. I looked at the implementer's screenshots (375, 1440) and my own 768 capture.

Contrast (Contrast principle): all >= 4.5:1, see review-feature-1.md. Lowest is the placeholder at 4.76:1 (slate-500 on white). States measured: rest, hover, focus.
- +tag: hover indigo-600 6.29
- + new action: hover indigo-600 6.29
- edit: hover slate-800 14.63
Backgrounds: all targets sit on white (card, popover); no dark backgrounds are involved. Alpha backgrounds are handled by the helper.

Visual check
- 375: popover docked at the bottom, placeholder and "Click to add a comment" are readable; no overflow, layout unchanged.
- 768: "+ new action" and edit controls are readable; the hint is readable; +tag focus ring visible.
- 1440: all visible controls readable; the edit control is now slightly stronger than the neighbouring "promote" link; acceptable.

Non-blocking
1. The 768 px point is the known non-blocking issue (layout, not contrast).
2. The `10px` edit / promote controls remain small touch targets (outside this task; Touch target principle).
3. Placeholder rendering looks bold in the popover screenshots; pre-existing style, not part of this change.
