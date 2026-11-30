#!/usr/bin/env python3
"""Pi-rpc bridge push daemon entrypoint (ADR 0044). Started by
start-pi-bridge.sh, not meant to be run directly in production -- see that
script for the env vars it reads via bridges.config.load_config()
(PI_BRIDGE_DOC / PI_BRIDGE_GROUP -- set exactly one --, PI_BRIDGE_HUB_URL,
PI_BRIDGE_AGENT_ID, PI_BRIDGE_PI_COMMAND, PI_BRIDGE_POLL_INTERVAL).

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

from bridges.config import load_config  # noqa: E402
from bridges.daemon import PiBridgeDaemon  # noqa: E402
from bridges.hub_client import HubClient  # noqa: E402
from bridges.pi_rpc import PiRpcBridge  # noqa: E402


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    config = load_config()
    if config.doc is None and config.group is None:
        print(
            "error: set PI_BRIDGE_DOC=<slug> or PI_BRIDGE_GROUP=<group> before running this",
            file=sys.stderr,
        )
        raise SystemExit(1)

    # trust_env=False: the hub is always localhost-only (ADR 0008), so an
    # inherited HTTP_PROXY/HTTPS_PROXY from this machine's own environment
    # (e.g. a corporate proxy) must never be allowed to intercept a call
    # that was always meant to stay on 127.0.0.1.
    http = httpx.Client(base_url=config.hub_url, timeout=10.0, trust_env=False)
    hub = HubClient(http)
    bridge = PiRpcBridge(pi_command=config.pi_command)
    daemon = PiBridgeDaemon(hub, bridge, agent_id=config.agent_id)

    if config.doc is not None:
        daemon.watch_doc(config.doc)
    if config.group is not None:
        daemon.watch_group(config.group)

    logging.getLogger("pi_bridge").info(
        "pi-rpc bridge watching %s (hub=%s, agent_id=%s, pi=%s)",
        config.doc or f"group:{config.group}", config.hub_url, config.agent_id, config.pi_command,
    )
    daemon.run_forever(group=config.group, poll_interval_seconds=config.poll_interval_seconds)


if __name__ == "__main__":
    main()
