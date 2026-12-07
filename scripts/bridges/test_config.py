"""Tests for bridges/config.py's env-var loading (ADR 0044). Not part of the
main pytest suite, same precedent as test_pi_rpc.py: run directly with
`.venv/bin/python -m pytest scripts/bridges/`.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # scripts/

from bridges.config import _DEFAULT_PI_SKILL_PROMPT_PATH, load_config  # noqa: E402


def test_skill_prompt_path_defaults_to_shipped_file(monkeypatch):
    monkeypatch.delenv("PI_BRIDGE_SKILL_PROMPT_PATH", raising=False)
    config = load_config()
    assert config.pi_skill_prompt_path == _DEFAULT_PI_SKILL_PROMPT_PATH
    assert config.pi_skill_prompt_path.is_file()


def test_skill_prompt_path_overridable(monkeypatch, tmp_path):
    custom = tmp_path / "other_prompt.md"
    monkeypatch.setenv("PI_BRIDGE_SKILL_PROMPT_PATH", str(custom))
    config = load_config()
    assert config.pi_skill_prompt_path == custom


def test_skill_prompt_path_disabled_by_empty_string(monkeypatch):
    monkeypatch.setenv("PI_BRIDGE_SKILL_PROMPT_PATH", "")
    config = load_config()
    assert config.pi_skill_prompt_path is None


def test_heartbeat_interval_defaults_to_thirty_seconds(monkeypatch):
    monkeypatch.delenv("PI_BRIDGE_HEARTBEAT_INTERVAL", raising=False)
    assert load_config().heartbeat_interval_seconds == 30.0


def test_heartbeat_interval_overridable(monkeypatch):
    monkeypatch.setenv("PI_BRIDGE_HEARTBEAT_INTERVAL", "5")
    assert load_config().heartbeat_interval_seconds == 5.0
