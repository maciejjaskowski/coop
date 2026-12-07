#!/usr/bin/env bash
# Start (or confirm running) the pi-rpc bridge push daemon (ADR 0044): a
# standalone HTTP client of this hub, not a launchd job -- start/stop it by
# hand. Safe to re-run: does nothing if a daemon already owns the PID in
# pi-bridge.pid.
#
# The daemon discovers which groups to bridge on its own by polling the
# hub's group listing -- no doc or group needs to be named here. Optional:
# PI_BRIDGE_REQUIRE_MARKER (default "1": only groups whose name starts with
# the "pi-" prefix are bridged; "0": every group in the hub is
# bridged, with no filtering at all -- a deliberate, unsafe-by-default
# opt-in, not a safe fallback), PI_BRIDGE_HUB_URL (default
# http://127.0.0.1:${INTERACTIVE_DOCS_PORT:-7010}, so one env var moves hub
# and bridge together), PI_BRIDGE_AGENT_ID (default pi-rpc-bridge),
# PI_BRIDGE_PI_COMMAND (default "pi"), PI_BRIDGE_POLL_INTERVAL (default 1.5,
# seconds).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
PIDFILE=pi-bridge.pid

# The pi subprocess (ADR 0044) is launched by the daemon below via the bare
# command "pi", resolved on the daemon's own inherited PATH. On machines
# where pi is installed via nvm (not on the default PATH), a plain shell
# that hasn't run `nvm use` has no pi/node on PATH at all, so every pi
# subprocess fails with FileNotFoundError instead of starting. Source nvm's
# own init script here (nvm's documented way to pick this up in
# non-interactive scripts) and switch to the default alias so the daemon
# -- and anything it forks -- inherits a working PATH. Never let this
# block starting the daemon: if nvm isn't installed or `nvm use` fails for
# some reason, fall through and keep going with whatever PATH we already
# have.
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
if [[ -s "$NVM_DIR/nvm.sh" ]]; then
  set +u
  # shellcheck disable=SC1091
  . "$NVM_DIR/nvm.sh"
  nvm use default >/dev/null 2>&1 || true
  set -u
fi

export PI_BRIDGE_HUB_URL="${PI_BRIDGE_HUB_URL:-http://127.0.0.1:${INTERACTIVE_DOCS_PORT:-7010}}"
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
