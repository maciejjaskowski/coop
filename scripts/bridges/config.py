"""Env-var config for the pi-rpc bridge daemon (ADR 0044). The only place
`scripts/bridges` reads environment variables directly, mirroring
`interactive_docs.storage.Config`'s own "never read env vars directly,
always through a config object" discipline (`agents/dev-practices.md`),
scoped to this package's own boundary since `scripts/` sits outside
`src/`'s tach-governed modules (ADR 0025) and can't import `storage.Config`
itself (this process has no hub-side filesystem access at all, per ADR
0044's HTTP-only design).
"""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class BridgeConfig:
    hub_url: str = "http://127.0.0.1:7010"
    agent_id: str = "pi-rpc-bridge"
    pi_command: str = "pi"
    poll_interval_seconds: float = 1.5
    doc: str | None = None
    group: str | None = None


def load_config() -> BridgeConfig:
    return BridgeConfig(
        hub_url=os.environ.get("PI_BRIDGE_HUB_URL", "http://127.0.0.1:7010"),
        agent_id=os.environ.get("PI_BRIDGE_AGENT_ID", "pi-rpc-bridge"),
        pi_command=os.environ.get("PI_BRIDGE_PI_COMMAND", "pi"),
        poll_interval_seconds=float(os.environ.get("PI_BRIDGE_POLL_INTERVAL", "1.5")),
        doc=os.environ.get("PI_BRIDGE_DOC") or None,
        group=os.environ.get("PI_BRIDGE_GROUP") or None,
    )
