"""TokenUsageSource abstraction and its OTel/VictoriaMetrics implementation
(ADR 0032). OTelTokenUsageSource is exercised against a real local HTTP
server (fake, not mocked -- agents/TESTING.md "Faking vs mocking"), since a
PromQL-shaped response is the actual contract being tested, not just "some
function got called".
"""
import json
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from interactive_docs.token_usage import OTelTokenUsageSource, TokenUsage


class _FakePromQLHandler(BaseHTTPRequestHandler):
    # Set by each test via a class attribute before the server starts --
    # maps a `type` label value to the scalar PromQL result to return.
    values: dict[str, float] = {}

    def do_GET(self) -> None:  # noqa: N802 (BaseHTTPRequestHandler's own name)
        query = parse_qs(urlparse(self.path).query).get("query", [""])[0]
        token_type = None
        for candidate in ("input", "output", "cacheRead", "cacheCreation"):
            if f'type="{candidate}"' in query:
                token_type = candidate
                break
        value = self.values.get(token_type)
        body = {"status": "success", "data": {"resultType": "vector", "result": []}}
        if value is not None:
            body["data"]["result"] = [{"metric": {}, "value": [0, str(value)]}]
        payload = json.dumps(body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args: object) -> None:  # silence test output
        pass


def _run_fake_vm(values: dict[str, float]):
    handler = type("Handler", (_FakePromQLHandler,), {"values": values})
    server = HTTPServer(("127.0.0.1", 0), handler)
    # A short poll_interval keeps each test's server.shutdown() fast --
    # shutdown() blocks for up to one poll cycle of serve_forever's default
    # (0.5s), which alone would blow the 0.1s per-test speed budget.
    thread = threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True)
    thread.start()
    return server


def test_usage_for_session_sums_all_four_token_types():
    server = _run_fake_vm({"input": 100, "output": 50, "cacheRead": 10, "cacheCreation": 5})
    try:
        source = OTelTokenUsageSource(f"http://127.0.0.1:{server.server_port}")
        usage = source.usage_for_session(
            "agent-a",
            datetime(2026, 1, 1, tzinfo=timezone.utc),
            datetime(2026, 1, 1, 0, 5, tzinfo=timezone.utc),
        )
        assert usage == TokenUsage(
            input_tokens=100, output_tokens=50,
            cache_read_input_tokens=10, cache_creation_input_tokens=5,
        )
        assert usage.as_dict()["total_tokens"] == 165
    finally:
        server.shutdown()


def test_usage_for_session_missing_types_default_to_zero():
    server = _run_fake_vm({"input": 20})
    try:
        source = OTelTokenUsageSource(f"http://127.0.0.1:{server.server_port}")
        usage = source.usage_for_session(
            "agent-a",
            datetime(2026, 1, 1, tzinfo=timezone.utc),
            datetime(2026, 1, 1, 0, 5, tzinfo=timezone.utc),
        )
        assert usage == TokenUsage(
            input_tokens=20, output_tokens=0,
            cache_read_input_tokens=0, cache_creation_input_tokens=0,
        )
    finally:
        server.shutdown()


def test_usage_for_session_returns_none_when_backend_has_nothing():
    server = _run_fake_vm({})
    try:
        source = OTelTokenUsageSource(f"http://127.0.0.1:{server.server_port}")
        usage = source.usage_for_session(
            "agent-a",
            datetime(2026, 1, 1, tzinfo=timezone.utc),
            datetime(2026, 1, 1, 0, 5, tzinfo=timezone.utc),
        )
        assert usage is None
    finally:
        server.shutdown()


def test_usage_for_session_returns_none_when_backend_unreachable():
    # No server bound to this port -- an unreachable backend must be treated
    # as "no data" (ADR 0032), never raise and never block the caller.
    source = OTelTokenUsageSource("http://127.0.0.1:1", timeout=0.2)
    usage = source.usage_for_session(
        "agent-a",
        datetime(2026, 1, 1, tzinfo=timezone.utc),
        datetime(2026, 1, 1, 0, 5, tzinfo=timezone.utc),
    )
    assert usage is None
