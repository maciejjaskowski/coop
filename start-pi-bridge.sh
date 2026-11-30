#!/usr/bin/env bash
# Start (or confirm running) the pi-rpc bridge push daemon (ADR 0044): a
# standalone HTTP client of this hub, not a launchd job -- start/stop it by
# hand. Safe to re-run: does nothing if a daemon already owns the PID in
# pi-bridge.pid.
#
# Set exactly one of PI_BRIDGE_DOC=<slug> or PI_BRIDGE_GROUP=<group> before
# calling this script. Optional: PI_BRIDGE_HUB_URL (default
# http://127.0.0.1:7010), PI_BRIDGE_AGENT_ID (default pi-rpc-bridge),
# PI_BRIDGE_PI_COMMAND (default "pi"), PI_BRIDGE_POLL_INTERVAL (default 1.5,
# seconds).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
PIDFILE=pi-bridge.pid

export INTERACTIVE_DOCS_DATA="${INTERACTIVE_DOCS_DATA:-$HOME/interactive-docs-data}"
mkdir -p "$INTERACTIVE_DOCS_DATA"

if [[ -z "${PI_BRIDGE_DOC:-}" && -z "${PI_BRIDGE_GROUP:-}" ]]; then
  echo "error: set PI_BRIDGE_DOC=<slug> or PI_BRIDGE_GROUP=<group> before calling this script" >&2
  exit 1
fi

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
echo "pi-rpc bridge started (pid $(cat "$PIDFILE")), watching ${PI_BRIDGE_DOC:-group:$PI_BRIDGE_GROUP} (log: $INTERACTIVE_DOCS_DATA/pi-bridge.log)"
