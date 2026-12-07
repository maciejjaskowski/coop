#!/usr/bin/env bash
# Start (or confirm running) the interactive-doc hub server on localhost:$INTERACTIVE_DOCS_PORT
# (default 7010), e.g. INTERACTIVE_DOCS_PORT=8010 ./start-hub.sh.
# Safe to re-run: does nothing if a server already owns the PID in hub.pid.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
PORT="${INTERACTIVE_DOCS_PORT:-7010}"
export INTERACTIVE_DOCS_PORT="$PORT"
PIDFILE=hub.pid

# Doc content (work content, comments, etc.) lives outside this repo by
# default, so the repo itself can be published without carrying any of it.
# Override by exporting INTERACTIVE_DOCS_DATA before calling this script.
export INTERACTIVE_DOCS_DATA="${INTERACTIVE_DOCS_DATA:-$HOME/interactive-docs-data}"
mkdir -p "$INTERACTIVE_DOCS_DATA"

if [[ -f "$PIDFILE" ]] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
  echo "hub already running (pid $(cat "$PIDFILE")) on http://127.0.0.1:${PORT}/"
  exit 0
fi

PYTHON=.venv/bin/python3
if [[ ! -x "$PYTHON" ]]; then
  echo "error: $PYTHON not found. Run 'uv sync' to create the virtualenv." >&2
  exit 1
fi

PYTHONPATH="$(pwd)/src${PYTHONPATH:+:$PYTHONPATH}" \
  nohup "$PYTHON" -m interactive_docs.app "$PORT" >> "$INTERACTIVE_DOCS_DATA/hub.log" 2>&1 &
echo $! > "$PIDFILE"
sleep 0.3
echo "hub started (pid $(cat "$PIDFILE")) on http://127.0.0.1:${PORT}/ (data: $INTERACTIVE_DOCS_DATA)"
