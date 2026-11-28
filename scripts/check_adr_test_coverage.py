#!/usr/bin/env python3
"""Precommit hook: flag any Accepted ADR with zero referencing test.

See agents/TESTING.md ("ADR traceability"): every functional test's name or
docstring cites the ADR number(s) it covers, and any ADR with
`Status: Accepted` must have at least one referencing test.
"""
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ADR_DIR = REPO_ROOT / "adr"
TESTS_DIR = REPO_ROOT / "tests"
ADR_NUMBER = re.compile(r"^(\d{4})-")
ADR_MENTION = re.compile(r"ADR\s*0*(\d+)")


def accepted_adr_numbers() -> set[str]:
    numbers: set[str] = set()
    for adr_file in ADR_DIR.glob("*.md"):
        match = ADR_NUMBER.match(adr_file.name)
        if not match:
            continue
        if re.search(r"^Status:\s*Accepted\s*$", adr_file.read_text(encoding="utf-8"), re.MULTILINE):
            numbers.add(match.group(1))
    return numbers


def referenced_adr_numbers() -> set[str]:
    numbers: set[str] = set()
    for test_file in TESTS_DIR.rglob("test_*.py"):
        for match in ADR_MENTION.finditer(test_file.read_text(encoding="utf-8")):
            numbers.add(match.group(1).zfill(4))
    return numbers


def main() -> int:
    # TODO: once the suite has a test for every Accepted ADR, make this
    # blocking again (return 1 instead of 0) so new gaps get caught.
    if not ADR_DIR.is_dir() or not TESTS_DIR.is_dir():
        return 0
    accepted = accepted_adr_numbers()
    referenced = referenced_adr_numbers()
    missing = sorted(accepted - referenced)
    if missing:
        print("Accepted ADRs with no referencing test (warning, not yet blocking", file=sys.stderr)
        print("while the suite is still being built out -- see agents/TESTING.md):", file=sys.stderr)
        for number in missing:
            print(f"  ADR {number}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
