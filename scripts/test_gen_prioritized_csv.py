"""Tests for gen_prioritized_csv.py: ordering, stability, blocked last, --check."""
import csv
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gen_prioritized_csv  # noqa: E402

SCRIPT = Path(__file__).resolve().parent / "gen_prioritized_csv.py"
REPO_TODO = Path(__file__).resolve().parent.parent / "tasks" / "todo"
REPO_CSV = Path(__file__).resolve().parent.parent / "tasks" / "prioritized.csv"
ALLOWED_PRIORITIES = {"P1", "P2", "P3", "blocked"}


def _task(todo: Path, name: str, priority: str | None) -> None:
    priority_line = f"priority: {priority}\n" if priority is not None else ""
    (todo / f"{name}.md").write_text(
        f"---\nadr: []\nseverity: low\n{priority_line}---\n\n# {name}\n", encoding="utf-8"
    )


def _run(todo: Path, csv_path: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--todo-dir", str(todo), "--csv", str(csv_path), *extra],
        capture_output=True,
        text=True,
    )


def _names(csv_path: Path) -> list[str]:
    with csv_path.open(encoding="utf-8", newline="") as handle:
        rows = [row[0] for row in csv.reader(handle)]
    assert rows[0] == "task_name"
    return rows[1:]


@pytest.fixture
def workspace(tmp_path: Path) -> tuple[Path, Path]:
    todo = tmp_path / "todo"
    todo.mkdir()
    return todo, tmp_path / "prioritized.csv"


def test_orders_p1_p2_p3_then_blocked(workspace):
    todo, csv_path = workspace
    for name, priority in [("d", "blocked"), ("c", "P3"), ("b", "P2"), ("a", "P1")]:
        _task(todo, name, priority)
    assert _run(todo, csv_path).returncode == 0
    assert _names(csv_path) == ["a", "b", "c", "d"]


def test_blocked_is_last_even_when_listed_first(workspace):
    todo, csv_path = workspace
    csv_path.write_text("task_name\nz\na\n", encoding="utf-8")
    _task(todo, "z", "blocked")
    _task(todo, "a", "P3")
    _run(todo, csv_path)
    assert _names(csv_path) == ["a", "z"]


def test_keeps_existing_order_within_a_priority(workspace):
    todo, csv_path = workspace
    csv_path.write_text("task_name\nzeta\nmid\nalpha\n", encoding="utf-8")
    for name in ("alpha", "mid", "zeta"):
        _task(todo, name, "P2")
    _run(todo, csv_path)
    assert _names(csv_path) == ["zeta", "mid", "alpha"]


def test_new_tasks_append_alphabetically_within_their_priority(workspace):
    todo, csv_path = workspace
    csv_path.write_text("task_name\nold-b\nold-a\n", encoding="utf-8")
    for name in ("old-a", "old-b", "new-y", "new-x"):
        _task(todo, name, "P2")
    _run(todo, csv_path)
    assert _names(csv_path) == ["old-b", "old-a", "new-x", "new-y"]


def test_removed_tasks_leave_the_csv(workspace):
    todo, csv_path = workspace
    csv_path.write_text("task_name\ngone\nkept\n", encoding="utf-8")
    _task(todo, "kept", "P1")
    _run(todo, csv_path)
    assert _names(csv_path) == ["kept"]


def test_missing_priority_is_an_error(workspace):
    todo, csv_path = workspace
    _task(todo, "no-priority", None)
    result = _run(todo, csv_path)
    assert result.returncode != 0
    assert "no-priority.md" in result.stderr
    assert not csv_path.exists()


def test_unknown_priority_is_an_error(workspace):
    todo, csv_path = workspace
    _task(todo, "odd", "P9")
    result = _run(todo, csv_path)
    assert result.returncode != 0
    assert "P9" in result.stderr


def test_check_passes_when_csv_is_current(workspace):
    todo, csv_path = workspace
    _task(todo, "a", "P1")
    _run(todo, csv_path)
    assert _run(todo, csv_path, "--check").returncode == 0


def test_check_fails_when_csv_differs_and_leaves_it_untouched(workspace):
    todo, csv_path = workspace
    _task(todo, "a", "P1")
    csv_path.write_text("task_name\nstale\n", encoding="utf-8")
    assert _run(todo, csv_path, "--check").returncode != 0
    assert csv_path.read_text(encoding="utf-8") == "task_name\nstale\n"


def test_check_fails_when_csv_is_missing(workspace):
    todo, csv_path = workspace
    _task(todo, "a", "P1")
    assert _run(todo, csv_path, "--check").returncode != 0


def test_repository_csv_rows_match_todo_files():
    assert sorted(_names(REPO_CSV)) == sorted(path.stem for path in REPO_TODO.glob("*.md"))


def test_repository_csv_is_current():
    result = subprocess.run([sys.executable, str(SCRIPT), "--check"], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_every_repository_todo_file_has_an_allowed_priority():
    for path in REPO_TODO.glob("*.md"):
        assert gen_prioritized_csv.read_priority(path) in ALLOWED_PRIORITIES, path.name


def test_existing_order_skips_the_header_by_value_not_position(workspace):
    _, csv_path = workspace
    csv_path.write_text("zeta\ntask_name\nalpha\n", encoding="utf-8")
    assert gen_prioritized_csv.read_existing_order(csv_path) == ["zeta", "alpha"]


def test_new_tasks_sort_alphabetically_whatever_the_directory_listing_order(workspace, monkeypatch):
    todo, csv_path = workspace
    for name in ("new-a", "new-b", "new-c"):
        _task(todo, name, "P2")
    real_glob = Path.glob
    monkeypatch.setattr(Path, "glob", lambda self, pattern: iter(sorted(real_glob(self, pattern), reverse=True)))
    assert gen_prioritized_csv.prioritized_names(todo, csv_path) == ["new-a", "new-b", "new-c"]
