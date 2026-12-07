#!/usr/bin/env python3
"""Pi-rpc bridge push daemon entrypoint (ADR 0044). Started by
start-pi-bridge.sh, not meant to be run directly in production -- see that
script for the env vars it reads via bridges.config.load_config()
(PI_BRIDGE_REQUIRE_MARKER, PI_BRIDGE_HUB_URL, PI_BRIDGE_AGENT_ID,
PI_BRIDGE_PI_COMMAND, PI_BRIDGE_POLL_INTERVAL, PI_BRIDGE_SKILL_PROMPT_PATH).

Not part of the hub's own request-serving process and not invoked by any
Claude Code hook -- a standalone process the same way
scripts/collect_metrics.py is (ADR 0027's precedent), except driven by its
own poll loop (run_forever) rather than cron, since it needs to keep each
doc's `pi --mode rpc` subprocess alive between polls.
"""
from __future__ import annotations

import logging
import os
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _SCRIPT_DIR)

import httpx  # noqa: E402

from bridges.config import LOGGER_NAME, load_config  # noqa: E402
from bridges.daemon import PiBridgeDaemon  # noqa: E402
from bridges.hub_client import HubClient  # noqa: E402
from bridges.pi_rpc import PiRpcBridge  # noqa: E402


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    config = load_config()

    # trust_env=False: the hub is always localhost-only (ADR 0008), so an
    # inherited HTTP_PROXY/HTTPS_PROXY from this machine's own environment
    # (e.g. a corporate proxy) must never be allowed to intercept a call
    # that was always meant to stay on 127.0.0.1.
    http = httpx.Client(base_url=config.hub_url, timeout=10.0, trust_env=False)
    hub = HubClient(http)
    bridge = PiRpcBridge(
        pi_command=config.pi_command,
        skill_prompt_path=config.pi_skill_prompt_path,
        hub_url=config.hub_url,
    )
    daemon = PiBridgeDaemon(
        hub,
        bridge,
        agent_id=config.agent_id,
        cursor_path=config.cursor_file_path,
        heartbeat_interval_seconds=config.heartbeat_interval_seconds,
    )

    logging.getLogger(LOGGER_NAME).info(
        "pi-rpc bridge starting (require_marker=%s, hub=%s, agent_id=%s, pi=%s)",
        config.require_marker, config.hub_url, config.agent_id, config.pi_command,
    )
    daemon.run_forever(
        require_marker=config.require_marker,
        poll_interval_seconds=config.poll_interval_seconds,
    )


if __name__ == "__main__":
    main()
