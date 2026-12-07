#!/usr/bin/env python3
"""Precommit hook: fail if a module uses a private name of another module.

See agents/TESTING.md ("Cross-module private-use guard"). Scans the
interactive_docs sources, the tests/ files and the scripts/ files with `ast`.
"""
import ast
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIR = REPO_ROOT / "src" / "interactive_docs"
TEST_DIR = REPO_ROOT / "tests"
SCRIPTS_DIR = REPO_ROOT / "scripts"
PACKAGE_NAME = "interactive_docs"
PRIVATE_PREFIX = "_"
DUNDER_PREFIX = "__"


def _is_private(name: str) -> bool:
    return name.startswith(PRIVATE_PREFIX) and not name.startswith(DUNDER_PREFIX)


def _is_relative_import(node: ast.ImportFrom) -> bool:
    return node.level > 0


def _is_package_import(node: ast.ImportFrom) -> bool:
    return (node.module or "").startswith(PACKAGE_NAME)


def _root_name(node: ast.expr) -> str | None:
    while isinstance(node, ast.Attribute):
        node = node.value
    return node.id if isinstance(node, ast.Name) else None


def _imported_module_names(tree: ast.AST) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update((alias.asname or alias.name).split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and (
            node.module == PACKAGE_NAME or (_is_relative_import(node) and node.module is None)
        ):
            names.update(alias.asname or alias.name for alias in node.names)
    return names


def private_uses(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules = _imported_module_names(tree)
    violations = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Attribute)
            and _is_private(node.attr)
            and _root_name(node.value) in modules
        ):
            violations.append(f"{path.name}:{node.lineno} {ast.unparse(node)}")
        if isinstance(node, ast.ImportFrom) and (
            _is_package_import(node) or _is_relative_import(node)
        ):
            violations.extend(
                f"{path.name}:{node.lineno} import {alias.name}"
                for alias in node.names
                if alias.name.startswith(PRIVATE_PREFIX)
            )
    return violations


def scan(source_dir: Path, test_dir: Path, scripts_dir: Path) -> list[str]:
    files = (
        sorted(source_dir.glob("*.py"))
        + sorted(test_dir.glob("test_*.py"))
        + sorted(scripts_dir.rglob("*.py"))
    )
    return [violation for path in files for violation in private_uses(path)]


def main() -> int:
    violations = scan(SOURCE_DIR, TEST_DIR, SCRIPTS_DIR)
    if violations:
        print("Modules using a private name of another module:", file=sys.stderr)
        for violation in violations:
            print(f"  {violation}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
