"""ADR 0005: one process, one lock -- _write_lock serializes concurrent
writers. A single fast in-process two-thread test, not a stress test (this
system targets single-user scale, not high concurrency).
"""

import threading
import time

from interactive_docs import storage


def test_write_lock_serializes_two_threads():
    order = []

    def worker(name, hold_seconds):
        with storage._write_lock:
            order.append(f"{name}-start")
            time.sleep(hold_seconds)
            order.append(f"{name}-end")

    first = threading.Thread(target=worker, args=("first", 0.02))
    second = threading.Thread(target=worker, args=("second", 0.0))

    first.start()
    time.sleep(0.005)  # give `first` time to acquire the lock before `second` tries
    second.start()
    first.join()
    second.join()

    assert order == ["first-start", "first-end", "second-start", "second-end"]
