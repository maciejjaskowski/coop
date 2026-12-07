# Feature review 2 - show-danger-colour-and-announce-armed-hand-over-stop (b01fc1e)

Verdict: APPROVED

Verified: new UI file 24 passed (scripts/ui_review_env.sh); backend 501 passed; tach check OK.
Mutants (git archive copy, each twice): write-guard in announceArmedStop removed -> no-repeat-write test fails (4 writes vs 0); Escape listener removed -> escape test fails. Both killed.

Round 1 findings
1. Repeated announcement: FIXED. announceArmedStop writes only when text differs; MutationObserver test covers it.
2. Language switch while armed, second-click clearing: FIXED, both tested. [data-language] exempt in keepsHandOverStopArmed.
3. Armed-stop colour, live region en/pl, disarm paths (timer, click elsewhere, focusin/Tab, Escape): met and tested. Focus restored after rebuild (Escape and timer focus tests).

Findings
1. (low, nit) test_adr_0056_second_click_stop_clears_the_announcement ends with a weak `count()==0 or ...` assertion; the wait_for_function before it carries the check.
2. (low, nit) The document-level Escape disarm also runs when Escape closes other UI; harmless (disarm only).
