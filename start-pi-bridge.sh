#!/usr/bin/env bash
# Start (or confirm running) the pi-rpc bridge push daemon (ADR 0044): a
# standalone HTTP client of this hub, not a launchd job -- start/stop it by
# hand. Safe to re-run: does nothing if a daemon already owns the PID in
# pi-bridge.pid.
#
# The daemon discovers which groups to bridge on its own by polling the
# hub's group listing -- no doc or group needs to be named here. Optional:
# PI_BRIDGE_REQUIRE_MARKER (default "1": only groups whose name contains the
# literal substring "[PI]" are bridged; "0": every group in the hub is
# bridged, with no filtering at all -- a deliberate, unsafe-by-default
# opt-in, not a safe fallback), PI_BRIDGE_HUB_URL (default
# http://127.0.0.1:7010), PI_BRIDGE_AGENT_ID (default pi-rpc-bridge),
# PI_BRIDGE_PI_COMMAND (default "pi"), PI_BRIDGE_POLL_INTERVAL (default 1.5,
# seconds).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
PIDFILE=pi-bridge.pid

export INTERACTIVE_DOCS_DATA="${INTERACTIVE_DOCS_DATA:-$HOME/interactive-docs-data}"
mkdir -p "$INTERACTIVE_DOCS_DATA"

if [[ -f "$PIDFILE" ]] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
  echo "pi-rpc bridge already running (pid $(cat "$PIDFILE"))"
  exit 0
fi

PYTHON=.venv/bin/python3
if [[ ! -x "$PYTHON" ]]; then
  echo "error: $PYTHON not found. Run 'uv sync' to create the virtualenv." >&2
  exit 1
fi

nohup "$PYTHON" scripts/pi_bridge.py >> "$INTERACTIVE_DOCS_DATA/pi-bridge.log" 2>&1 &
echo $! > "$PIDFILE"
sleep 0.3
echo "pi-rpc bridge started (pid $(cat "$PIDFILE")), require_marker=${PI_BRIDGE_REQUIRE_MARKER:-1} (log: $INTERACTIVE_DOCS_DATA/pi-bridge.log)"
