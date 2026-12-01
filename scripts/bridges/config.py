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
from pathlib import Path

# scripts/bridges/pi_skill_prompt.md, resolved relative to this file's own
# location (not the process cwd) so the default works no matter where the
# daemon is launched from.
_DEFAULT_PI_SKILL_PROMPT_PATH = Path(__file__).resolve().parent / "pi_skill_prompt.md"


@dataclass(frozen=True)
class BridgeConfig:
    hub_url: str = "http://127.0.0.1:7010"
    agent_id: str = "pi-rpc-bridge"
    pi_command: str = "pi"
    poll_interval_seconds: float = 1.5
    require_marker: bool = True
    pi_skill_prompt_path: Path | None = _DEFAULT_PI_SKILL_PROMPT_PATH


def load_config() -> BridgeConfig:
    skill_prompt_env = os.environ.get("PI_BRIDGE_SKILL_PROMPT_PATH")
    pi_skill_prompt_path: Path | None
    if skill_prompt_env is None:
        pi_skill_prompt_path = _DEFAULT_PI_SKILL_PROMPT_PATH
    elif skill_prompt_env == "":
        # An operator explicitly opting out -- distinct from "unset", which
        # falls back to the default file shipped alongside this module.
        pi_skill_prompt_path = None
    else:
        pi_skill_prompt_path = Path(skill_prompt_env)

    return BridgeConfig(
        hub_url=os.environ.get("PI_BRIDGE_HUB_URL", "http://127.0.0.1:7010"),
        agent_id=os.environ.get("PI_BRIDGE_AGENT_ID", "pi-rpc-bridge"),
        pi_command=os.environ.get("PI_BRIDGE_PI_COMMAND", "pi"),
        poll_interval_seconds=float(os.environ.get("PI_BRIDGE_POLL_INTERVAL", "1.5")),
        require_marker=os.environ.get("PI_BRIDGE_REQUIRE_MARKER", "1") != "0",
        pi_skill_prompt_path=pi_skill_prompt_path,
    )
