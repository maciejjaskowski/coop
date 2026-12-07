"""Tests for check_no_cross_module_private_use.py: it reports a seeded
private use and passes a clean sample.

Not part of the main pytest suite (see agents/TESTING.md "Hook scripts").
Run directly:
`.venv/bin/python -m pytest scripts/test_check_no_cross_module_private_use.py`.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_no_cross_module_private_use as guard

CLEAN_SAMPLE = "from interactive_docs import storage\nstorage.read()\n"
ATTRIBUTE_VIOLATION = "from interactive_docs import storage\nstorage._hidden()\n"
IMPORT_VIOLATION = "from interactive_docs.storage import _hidden\n"
CHAINED_VIOLATION = "import interactive_docs\ninteractive_docs.storage._hidden()\n"
RELATIVE_IMPORT_VIOLATION = "from .storage import _hidden\n"
BARE_RELATIVE_IMPORT_VIOLATION = "from . import _hidden\n"
BARE_RELATIVE_MODULE_VIOLATION = "from . import storage\nstorage._hidden()\n"


def _make_tree(tmp_path: Path, source: str, location: str) -> tuple[Path, Path, Path]:
    source_dir = tmp_path / "src"
    test_dir = tmp_path / "tests"
    scripts_dir = tmp_path / "scripts"
    for directory in (source_dir, test_dir, scripts_dir):
        directory.mkdir()
    (tmp_path / location / "test_sample.py").write_text(source, encoding="utf-8")
    return source_dir, test_dir, scripts_dir


def _scan_sample(tmp_path: Path, source: str, location: str = "tests") -> list[str]:
    return guard.scan(*_make_tree(tmp_path, source, location))


def test_clean_sample_has_no_violations(tmp_path):
    assert _scan_sample(tmp_path, CLEAN_SAMPLE) == []


def test_private_attribute_access_is_reported(tmp_path):
    assert _scan_sample(tmp_path, ATTRIBUTE_VIOLATION) == ["test_sample.py:2 storage._hidden"]


def test_private_import_is_reported(tmp_path):
    assert _scan_sample(tmp_path, IMPORT_VIOLATION) == ["test_sample.py:1 import _hidden"]


def test_chained_attribute_access_is_reported(tmp_path):
    assert _scan_sample(tmp_path, CHAINED_VIOLATION) == [
        "test_sample.py:2 interactive_docs.storage._hidden"
    ]


def test_relative_import_is_reported(tmp_path):
    assert _scan_sample(tmp_path, RELATIVE_IMPORT_VIOLATION, "src") == [
        "test_sample.py:1 import _hidden"
    ]


def test_bare_relative_import_is_reported(tmp_path):
    assert _scan_sample(tmp_path, BARE_RELATIVE_IMPORT_VIOLATION, "src") == [
        "test_sample.py:1 import _hidden"
    ]


def test_bare_relative_module_attribute_is_reported(tmp_path):
    assert _scan_sample(tmp_path, BARE_RELATIVE_MODULE_VIOLATION, "src") == [
        "test_sample.py:2 storage._hidden"
    ]


def test_main_scans_scripts_directory(tmp_path, monkeypatch):
    source_dir, test_dir, scripts_dir = _make_tree(tmp_path, ATTRIBUTE_VIOLATION, "scripts")
    monkeypatch.setattr(guard, "SOURCE_DIR", source_dir)
    monkeypatch.setattr(guard, "TEST_DIR", test_dir)
    monkeypatch.setattr(guard, "SCRIPTS_DIR", scripts_dir)
    assert guard.main() == 1


def test_scripts_directory_is_scanned(tmp_path):
    assert _scan_sample(tmp_path, ATTRIBUTE_VIOLATION, "scripts") == ["test_sample.py:2 storage._hidden"]


def test_scripts_subdirectory_is_scanned(tmp_path):
    (tmp_path / "scripts" / "bridges").mkdir(parents=True)
    (tmp_path / "scripts" / "bridges" / "test_sample.py").write_text(
        ATTRIBUTE_VIOLATION, encoding="utf-8"
    )
    assert guard.scan(tmp_path / "src", tmp_path / "tests", tmp_path / "scripts") == [
        "test_sample.py:2 storage._hidden"
    ]


def test_real_tree_is_clean():
    assert guard.main() == 0
