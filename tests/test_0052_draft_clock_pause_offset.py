"""ADR 0052 (drafts): the clock pause offset of the in-flight UI test stays below the Draft debounce time."""

from draft_timing import CLOCK_PAUSE_OFFSET_BELOW_DEBOUNCE_MS

from interactive_docs import storage


def test_adr_0052_clock_pause_offset_stays_below_the_debounce_time():
    assert 0 < CLOCK_PAUSE_OFFSET_BELOW_DEBOUNCE_MS < storage.DRAFTS.save_debounce_ms
