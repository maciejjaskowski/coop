# UI review 2: remove-sent-stale-time-limit (commits 2ae1f0e, 90f9354)

Verdict: APPROVED

Method: real Chrome via Playwright (pytest harness on a `git archive` copy under $TMPDIR, throwaway in-process hub on a random port, never 8123/8161), en and pl, 375 and 1440 px, seeded old `sent` entry (sentAt 1 ms) plus a `failed` entry, POST aborted. Screenshots viewed: `screenshots-ui2/sent-{en,pl}-{375,1440}.png` and `sent-crop-*.png`.

## Round-1 findings
- U1 contrast: FIXED. Label colour rgb(146, 64, 14) (amber-800), computed opacity of label and ancestors = 1, on white: contrast about 7.1:1 (needs 4.5:1). Same at 375 and 1440, en and pl. Test `test_sent_label_has_text_contrast_on_white` passes at both widths.
- U4 wording: FIXED. "sent, waiting for the agent to read it" in all 4 combinations. At 375 px the label stays on the header line (right edge 331-334 px of 375).
- U2 (Outbox strings in English in pl mode): NOT fixed, deferred in the task file as a follow-up. In pl mode the sent label, "not sent, will retry", "retry now" and "copy text" are English (see sent-pl-375.png); the banner and the rest of the UI are Polish. Non-blocking (finding 1).
- U3 (44 px targets), U5 (focus ring) of "retry now" / "copy text": NOT fixed, deferred as follow-ups (pre-existing). Non-blocking (finding 2).

## Verified now
- Sent entry: 0 buttons, 0 `data-send-status=stale`. Failed entry still shows "retry now" and "copy text".
- No horizontal overflow: scrollWidth equals clientWidth in all 4 runs (375/375, 1440/1440).
- Only a `sending` bubble is dimmed; the sent bubble body is at full strength and still differs from a landed comment by the amber label.

## Findings
1. (should, follow-up task) Translate the Outbox labels through MESSAGE_CATALOGS (ADR 0054). Now that `sent` is permanent, Polish users see English for as long as the agent is silent. The task file says only "follow-ups"; create a task id.
2. (should, follow-up task) 44 px touch targets and `focus-visible` outline for "retry now" / "copy text" (52x20 and 51x20 px at 375 px in round 1; unchanged).
3. (nit) The label is 10 px; contrast passes, but the size is small for a long-lived state. Consider text-xs.
