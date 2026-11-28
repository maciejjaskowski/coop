#!/usr/bin/env python3
"""Precommit hook: fail if any test's `call` phase takes longer than 0.1s.

See agents/TESTING.md ("Speed"): precommit measures the execution time of
every test, anything over 0.1s is flagged.
"""
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
THRESHOLD_SECONDS = 0.1
DURATION_LINE = re.compile(r"^(\d+\.\d+)s\s+call\s+(\S+)$")


def _python() -> str:
    venv_python = REPO_ROOT / ".venv" / "bin" / "python"
    return str(venv_python) if venv_python.exists() else sys.executable


def main() -> int:
    result = subprocess.run(
        [_python(), "-m", "pytest", "--durations=0", "-q"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    NO_TESTS_COLLECTED = 5
    if result.returncode not in (0, NO_TESTS_COLLECTED):
        return result.returncode

    offenders = []
    for line in result.stdout.splitlines():
        match = DURATION_LINE.match(line.strip())
        if match and float(match.group(1)) > THRESHOLD_SECONDS:
            offenders.append((match.group(2), match.group(1)))

    if offenders:
        print("\nTests exceeding the 0.1s speed budget:", file=sys.stderr)
        for name, duration in offenders:
            print(f"  {duration}s  {name}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
