"""ADR 0008: localhost-only binding. ADR 0005: one real port, never hardcoded
into something a test could collide with.

A live socket-binding test would need real process/event-loop startup time
that risks blowing the 0.1s speed budget (see agents/TESTING.md) for a single
test, and FastAPI's TestClient (used everywhere else in this suite) never
opens a real socket at all, so it can't exercise this. Instead this asserts
the one place a host/port is ever actually bound -- the `uvicorn.run(...)`
call in `if __name__ == "__main__":` -- is hardcoded to 127.0.0.1, never
0.0.0.0 or another interface.
"""

from pathlib import Path

APP_SOURCE = (
    Path(__file__).resolve().parent.parent / "src" / "interactive_docs" / "app.py"
).read_text(encoding="utf-8")


def test_uvicorn_run_binds_to_loopback_only():
    assert 'uvicorn.run(app, host="127.0.0.1"' in APP_SOURCE
    assert "0.0.0.0" not in APP_SOURCE


def test_default_port_is_not_overridden_by_test_argv():
    # Importing interactive_docs.storage under pytest must not crash or pick
    # up pytest's own argv as a port -- PORT/DATA_DIR come only from env vars
    # at import time.
    from interactive_docs import storage

    assert isinstance(storage.PORT, int)
