#!/bin/bash
set -euo pipefail

PW_PYTHON="${UI_REVIEW_PW_PYTHON:-/tmp/claude/pw/bin/python}"
PW_BIN_DIR="$(dirname "$PW_PYTHON")"
VENV_BIN_DIR_NAME="bin"
REGEX_SPECIAL_CHARACTERS='[][\.*^$+?(){}|]'
PW_PYTHON_PATTERN="$(printf '%s' "$PW_PYTHON" | sed "s/${REGEX_SPECIAL_CHARACTERS}/\\\\&/g")"
MAX_RUNS="${UI_REVIEW_MAX_RUNS:-3}"
WAIT_TIMEOUT_SECONDS="${UI_REVIEW_WAIT_TIMEOUT_SECONDS:-600}"
POLL_SECONDS="${UI_REVIEW_POLL_SECONDS:-5}"
BASE_BRANCH="${UI_REVIEW_BASE_BRANCH:-upgrade}"
RUN_PATTERN="${UI_REVIEW_RUN_PATTERN:-^${PW_PYTHON_PATTERN} -m pytest -m ui}"

USAGE_TEXT="Usage: scripts/ui_review_env.sh <subcommand> [args]

  run <pytest args>     Run UI tests of the current worktree with Playwright. -m ui is always added.
                        Waits while ${MAX_RUNS} UI runs already run system-wide; gives up after
                        UI_REVIEW_WAIT_TIMEOUT_SECONDS (now ${WAIT_TIMEOUT_SECONDS}). The limit is advisory:
                        two starts at the same moment can both pass.
  python <script>       Run an ad-hoc Playwright script with the same environment.
  free-port             Print a free local port.
  check                 Verify that playwright imports and a browser (chromium, else chrome) launches.
                        Prints the one-time install commands if not. Installs nothing.
  new-worktree <task>   git worktree add <parent of this worktree>/<task> -b task/<task> ${BASE_BRANCH}
                        and link .venv to the sibling ${BASE_BRANCH} worktree (it must have a .venv).
                        <task> may contain only letters, digits, '.', '_' and '-'.
  --help                Print this text.

Environment: UI_REVIEW_PW_PYTHON, UI_REVIEW_MAX_RUNS, UI_REVIEW_WAIT_TIMEOUT_SECONDS,
UI_REVIEW_POLL_SECONDS, UI_REVIEW_BASE_BRANCH, UI_REVIEW_RUN_PATTERN."

if [ "${PW_BIN_DIR##*/}" = "$VENV_BIN_DIR_NAME" ]; then
  PW_VENV_DIR="$(dirname "$PW_BIN_DIR")"
  INSTALL_COMMANDS="One-time install (run it yourself, outside the sandbox):
  python3 -m venv ${PW_VENV_DIR}
  ${PW_PYTHON} -m pip install playwright
  ${PW_PYTHON} -m playwright install chromium"
else
  INSTALL_COMMANDS="One-time install (run it yourself, outside the sandbox).
${PW_PYTHON} is not in a venv bin directory, so no venv path is guessed. Use a Python that has pip:
  ${PW_PYTHON} -m pip install playwright
  ${PW_PYTHON} -m playwright install chromium"
fi

BROWSER_PROBE="from playwright.sync_api import Error, sync_playwright
with sync_playwright() as playwright:
    try:
        playwright.chromium.launch().close()
        print('bundled chromium works')
    except Error:
        playwright.chromium.launch(channel='chrome').close()
        print('bundled chromium missing; chrome channel works')"

FREE_PORT_PROBE="import socket
with socket.socket() as probe:
    probe.bind(('127.0.0.1', 0))
    print(probe.getsockname()[1])"

fail() {
  echo "$1" >&2
  exit 1
}

fail_usage() {
  echo "$1" >&2
  exit 2
}

worktree_root() {
  git rev-parse --show-toplevel
}

count_running_ui_runs() {
  local pids status=0
  pids="$(pgrep -f "$RUN_PATTERN")" || status=$?
  if [ "$status" -ge 2 ]; then
    fail "pgrep cannot list processes (exit ${status}); run with the sandbox off."
  fi
  RUNNING_COUNT=0
  if [ -n "$pids" ]; then
    RUNNING_COUNT="$(echo "$pids" | wc -l | tr -d ' ')"
  fi
}

wait_for_free_slot() {
  local started=$SECONDS
  count_running_ui_runs
  while [ "$RUNNING_COUNT" -ge "$MAX_RUNS" ]; do
    if [ $((SECONDS - started)) -ge "$WAIT_TIMEOUT_SECONDS" ]; then
      fail "Refused: ${MAX_RUNS} UI runs already run; waited ${WAIT_TIMEOUT_SECONDS}s."
    fi
    echo "waiting: ${MAX_RUNS} UI runs already run, retry in ${POLL_SECONDS}s" >&2
    sleep "$POLL_SECONDS"
    count_running_ui_runs
  done
}

export_playwright_environment() {
  local root site_packages
  root="$(worktree_root)"
  site_packages=("$root"/.venv/lib/python*/site-packages)
  [ -d "${site_packages[0]}" ] || fail "No ${root}/.venv/lib/python*/site-packages; create the .venv first."
  export PYTHONPATH="${site_packages[0]}:${root}/src"
}

enter_worktree_root() {
  cd "$(worktree_root)"
}

command_run() {
  export_playwright_environment
  enter_worktree_root
  wait_for_free_slot
  exec "$PW_PYTHON" -m pytest -m ui "$@"
}

command_python() {
  export_playwright_environment
  enter_worktree_root
  exec "$PW_PYTHON" "$@"
}

command_free_port() {
  python3 -c "$FREE_PORT_PROBE"
}

command_check() {
  [ -x "$PW_PYTHON" ] || fail "Missing ${PW_PYTHON}
${INSTALL_COMMANDS}"
  "$PW_PYTHON" -c "import playwright" 2>/dev/null || fail "playwright does not import in ${PW_PYTHON}
${INSTALL_COMMANDS}"
  "$PW_PYTHON" -c "$BROWSER_PROBE" || fail "neither bundled chromium nor chrome launches
${INSTALL_COMMANDS}"
}

command_new_worktree() {
  [ $# -eq 1 ] || fail_usage "$USAGE_TEXT"
  local task="$1" root parent target base_venv
  [[ "$task" =~ ^[A-Za-z0-9._-]+$ ]] || fail_usage "Invalid task name '${task}': use letters, digits, '.', '_' and '-' only."
  root="$(worktree_root)"
  parent="$(dirname "$root")"
  target="${parent}/${task}"
  base_venv="${parent}/${BASE_BRANCH}/.venv"
  [ -d "$base_venv" ] || fail "Missing ${base_venv}; new-worktree expects a sibling ${BASE_BRANCH} worktree with a .venv."
  git worktree add "$target" -b "task/${task}" "$BASE_BRANCH" >&2
  ln -s "../${BASE_BRANCH}/.venv" "${target}/.venv"
  echo "$target"
}

subcommand="${1:-}"
[ $# -eq 0 ] || shift
case "$subcommand" in
  run) command_run "$@" ;;
  python) command_python "$@" ;;
  free-port) command_free_port ;;
  check) command_check ;;
  new-worktree) command_new_worktree "$@" ;;
  --help | -h) echo "$USAGE_TEXT" ;;
  *) fail_usage "$USAGE_TEXT" ;;
esac
