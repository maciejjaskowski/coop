#!/usr/bin/env python3
import argparse
import csv
import io
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TODO_DIR = REPO_ROOT / "tasks" / "todo"
CSV_PATH = REPO_ROOT / "tasks" / "prioritized.csv"
CSV_HEADER = "task_name"
PREAMBLE_DELIMITER = "---"
PRIORITY_KEY = "priority"
PRIORITY_ORDER = ("P1", "P2", "P3", "blocked")
EXIT_CSV_DIFFERS = 1
EXIT_BAD_PRIORITY = 2


class PriorityError(Exception):
    pass


def read_priority(task_file: Path) -> str:
    lines = task_file.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != PREAMBLE_DELIMITER:
        raise PriorityError(f"{task_file.name}: no yaml preamble")
    for line in lines[1:]:
        if line.strip() == PREAMBLE_DELIMITER:
            break
        key, _, value = line.partition(":")
        if key.strip() == PRIORITY_KEY:
            priority = value.strip()
            if priority not in PRIORITY_ORDER:
                raise PriorityError(
                    f"{task_file.name}: priority {priority!r} is not one of {PRIORITY_ORDER}"
                )
            return priority
    raise PriorityError(f"{task_file.name}: preamble has no {PRIORITY_KEY}")


def read_existing_order(csv_path: Path) -> list[str]:
    if not csv_path.exists():
        return []
    with csv_path.open(encoding="utf-8", newline="") as handle:
        return [row[0] for row in csv.reader(handle) if row and row[0] != CSV_HEADER]


def prioritized_names(todo_dir: Path, csv_path: Path) -> list[str]:
    priorities = {path.stem: read_priority(path) for path in todo_dir.glob("*.md")}
    previous = read_existing_order(csv_path)
    previous_position = {name: index for index, name in enumerate(previous)}
    unknown_position = len(previous)

    def sort_key(name: str) -> tuple[int, int, str]:
        return (
            PRIORITY_ORDER.index(priorities[name]),
            previous_position.get(name, unknown_position),
            name,
        )

    return sorted(priorities, key=sort_key)


def render_csv(names: list[str]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow([CSV_HEADER])
    for name in names:
        writer.writerow([name])
    return buffer.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate tasks/prioritized.csv from task preambles.")
    parser.add_argument("--check", action="store_true", help="exit non-zero when the CSV differs")
    parser.add_argument("--todo-dir", type=Path, default=TODO_DIR)
    parser.add_argument("--csv", type=Path, default=CSV_PATH)
    args = parser.parse_args(argv)
    try:
        expected = render_csv(prioritized_names(args.todo_dir, args.csv))
    except PriorityError as error:
        print(error, file=sys.stderr)
        return EXIT_BAD_PRIORITY
    if args.check:
        current = args.csv.read_text(encoding="utf-8") if args.csv.exists() else ""
        if current != expected:
            print(f"{args.csv} is stale; run python scripts/gen_prioritized_csv.py", file=sys.stderr)
            return EXIT_CSV_DIFFERS
        return 0
    args.csv.write_text(expected, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
