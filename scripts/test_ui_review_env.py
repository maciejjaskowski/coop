"""Tests for ui_review_env.sh that need no browser."""
import os
import socket
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "ui_review_env.sh"
FAKE_PYTHON_BODY = '#!/bin/bash\necho "fake-python args=$* pythonpath=$PYTHONPATH"\n'
REGEX_SPECIAL_DIRECTORY_NAME = "sp+ec(i)[a]l{x}^$|?*.b"
RUNS_OF_THE_PYTHON_UNDER_TEST = 1
LIMIT_JUST_ABOVE_THE_COUNT = RUNS_OF_THE_PYTHON_UNDER_TEST + 1
LOOKALIKE_RUNS = 3
FAKE_PGREP_BODY = """#!/bin/bash
if [ -n "${FAKE_PGREP_FAIL:-}" ]; then echo "Cannot get process list" >&2; exit 3; fi
pattern="${@: -1}"
while read -r pid command; do
  [[ "$command" =~ $pattern ]] && echo "$pid" && found=1
done < "$FAKE_PS_FILE"
[ -n "${found:-}" ]
"""


def _executable(path: Path, body: str) -> Path:
    path.write_text(body, encoding="utf-8")
    path.chmod(0o755)
    return path


def _clean_env() -> dict[str, str]:
    """os.environ without GIT_* (the pre-push hook exports GIT_DIR, which breaks tmp repos)."""
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, env=_clean_env())


def _make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "upgrade"
    repo.mkdir()
    _git(repo, "init", "-b", "upgrade")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "--allow-empty", "-m", "init")
    (repo / ".venv" / "lib" / "python3.13" / "site-packages").mkdir(parents=True)
    return repo


def _env(tmp_path: Path, running: int, wrappers: int = 0, **extra: str) -> dict[str, str]:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    _executable(bin_dir / "pgrep", FAKE_PGREP_BODY)
    fake_python = _executable(tmp_path / "fake-python", FAKE_PYTHON_BODY)
    ps_lines = [f"{100 + n} {fake_python} -m pytest -m ui tests/ui/test_{n}.py" for n in range(running)]
    ps_lines += [f'{200 + n} zsh -c eval "{fake_python} -m pytest -m ui tests/ui/test_{n}.py"' for n in range(wrappers)]
    ps_file = tmp_path / "ps.txt"
    ps_file.write_text("\n".join(ps_lines) + "\n", encoding="utf-8")
    return {
        **_clean_env(),
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
        "FAKE_PS_FILE": str(ps_file),
        "UI_REVIEW_PW_PYTHON": str(fake_python),
        "UI_REVIEW_WAIT_TIMEOUT_SECONDS": "0",
        "UI_REVIEW_POLL_SECONDS": "1",
        **extra,
    }


def _run(args: list[str], cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["bash", str(SCRIPT), *args], cwd=cwd, env=env, capture_output=True, text=True)


def test_help_prints_every_subcommand(tmp_path):
    result = _run(["--help"], tmp_path, _clean_env())
    assert result.returncode == 0
    for subcommand in ("run", "python", "free-port", "check", "new-worktree"):
        assert subcommand in result.stdout


def test_unknown_subcommand_fails_with_usage(tmp_path):
    result = _run(["bogus"], tmp_path, _clean_env())
    assert result.returncode == 2
    assert "free-port" in result.stderr


def test_free_port_prints_a_bindable_port(tmp_path):
    result = _run(["free-port"], tmp_path, _clean_env())
    port = int(result.stdout.strip())
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", port))


def test_run_passes_pytest_args_and_pythonpath(tmp_path):
    repo = _make_repo(tmp_path)
    result = _run(["run", "tests/ui/test_x.py", "-rs"], repo, _env(tmp_path, running=2))
    assert result.returncode == 0
    assert "args=-m pytest -m ui tests/ui/test_x.py -rs" in result.stdout
    expected_path = f"{repo}/.venv/lib/python3.13/site-packages:{repo}/src"
    assert f"pythonpath={expected_path}" in result.stdout


def test_run_refuses_when_limit_is_reached(tmp_path):
    repo = _make_repo(tmp_path)
    result = _run(["run", "tests/ui/test_x.py"], repo, _env(tmp_path, running=3))
    assert result.returncode != 0
    assert "fake-python" not in result.stdout
    assert "3" in result.stderr


def test_run_does_not_count_wrapper_shells(tmp_path):
    repo = _make_repo(tmp_path)
    result = _run(["run", "tests/ui/test_x.py"], repo, _env(tmp_path, running=2, wrappers=2))
    assert result.returncode == 0, result.stderr


def test_run_fails_when_processes_cannot_be_listed(tmp_path):
    repo = _make_repo(tmp_path)
    result = _run(["run", "tests/ui/test_x.py"], repo, _env(tmp_path, running=0, FAKE_PGREP_FAIL="1"))
    assert result.returncode != 0
    assert "sandbox off" in result.stderr
    assert "fake-python" not in result.stdout


def test_run_fails_clearly_when_venv_is_missing(tmp_path):
    repo = _make_repo(tmp_path)
    (repo / ".venv" / "lib" / "python3.13" / "site-packages").rmdir()
    result = _run(["run", "tests/ui/test_x.py"], repo, _env(tmp_path, running=0))
    assert result.returncode != 0
    assert ".venv" in result.stderr


def test_run_limit_is_configurable(tmp_path):
    repo = _make_repo(tmp_path)
    env = _env(tmp_path, running=3, UI_REVIEW_MAX_RUNS="4")
    assert _run(["run", "tests/ui/test_x.py"], repo, env).returncode == 0


def test_run_waits_until_timeout_before_refusing(tmp_path):
    repo = _make_repo(tmp_path)
    env = _env(tmp_path, running=3, UI_REVIEW_WAIT_TIMEOUT_SECONDS="2")
    result = _run(["run", "tests/ui/test_x.py"], repo, env)
    assert result.returncode != 0
    assert "waiting" in result.stderr


def test_python_subcommand_uses_same_environment(tmp_path):
    repo = _make_repo(tmp_path)
    result = _run(["python", "probe.py"], repo, _env(tmp_path, running=0))
    assert "args=probe.py" in result.stdout
    assert f"{repo}/src" in result.stdout


def test_check_prints_install_commands_when_python_is_missing(tmp_path):
    env = _env(tmp_path, running=0, UI_REVIEW_PW_PYTHON=str(tmp_path / "missing-python"))
    result = _run(["check"], tmp_path, env)
    assert result.returncode != 0
    assert "playwright install chromium" in result.stderr


def test_check_prints_install_commands_when_browser_probe_fails(tmp_path):
    env = _env(tmp_path, running=0)
    _executable(Path(env["UI_REVIEW_PW_PYTHON"]), '#!/bin/bash\n[ "$2" = "import playwright" ] && exit 0\nexit 1\n')
    result = _run(["check"], tmp_path, env)
    assert result.returncode != 0
    assert "playwright install chromium" in result.stderr


def test_new_worktree_rejects_bad_task_names(tmp_path):
    repo = _make_repo(tmp_path)
    for name in ("a/b", "a b"):
        result = _run(["new-worktree", name], repo, _clean_env())
        assert result.returncode == 2
    assert not (tmp_path / "a").exists()


def test_new_worktree_fails_when_base_venv_is_missing(tmp_path):
    repo = _make_repo(tmp_path)
    (repo / ".venv" / "lib" / "python3.13" / "site-packages").rmdir()
    (repo / ".venv" / "lib" / "python3.13").rmdir()
    (repo / ".venv" / "lib").rmdir()
    (repo / ".venv").rmdir()
    result = _run(["new-worktree", "demo"], repo, _clean_env())
    assert result.returncode != 0
    assert not (tmp_path / "demo").exists()


def test_new_worktree_links_venv_of_base_worktree(tmp_path):
    repo = _make_repo(tmp_path)
    result = _run(["new-worktree", "demo"], repo, _clean_env())
    assert result.returncode == 0, result.stderr
    created = tmp_path / "demo"
    assert (created / ".venv").is_symlink()
    assert (created / ".venv").resolve() == (repo / ".venv").resolve()
    assert str(created) in result.stdout
    branch = subprocess.run(["git", "-C", str(created), "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True, env=_clean_env())
    assert branch.stdout.strip() == "task/demo"
    base = subprocess.run(["git", "-C", str(repo), "rev-parse", "upgrade"], capture_output=True, text=True, env=_clean_env())
    head = subprocess.run(["git", "-C", str(created), "rev-parse", "HEAD"], capture_output=True, text=True, env=_clean_env())
    assert head.stdout == base.stdout


def test_install_hint_does_not_guess_a_venv_for_a_python_outside_a_bin_directory(tmp_path):
    custom_python = tmp_path / "missing-python"
    result = _run(["check"], tmp_path, _env(tmp_path, running=0, UI_REVIEW_PW_PYTHON=str(custom_python)))
    assert "python3 -m venv" not in result.stderr
    assert f"{custom_python} -m pip install playwright" in result.stderr


def test_install_hint_creates_the_venv_for_a_python_in_a_bin_directory(tmp_path):
    venv_python = tmp_path / "pw" / "bin" / "python"
    result = _run(["check"], tmp_path, _env(tmp_path, running=0, UI_REVIEW_PW_PYTHON=str(venv_python)))
    assert f"python3 -m venv {tmp_path / 'pw'}" in result.stderr


def test_run_pattern_matches_the_python_path_literally(tmp_path):
    repo = _make_repo(tmp_path)
    dotted_python = _executable(tmp_path / "py.thon", FAKE_PYTHON_BODY)
    lookalike = tmp_path / "pyXthon"
    env = _env(tmp_path, running=0, UI_REVIEW_PW_PYTHON=str(dotted_python))
    Path(env["FAKE_PS_FILE"]).write_text(
        f"100 {dotted_python} -m pytest -m ui tests/ui/test_own.py\n"
        + "".join(f"{200 + n} {lookalike} -m pytest -m ui tests/ui/test_{n}.py\n" for n in range(LOOKALIKE_RUNS)),
        encoding="utf-8",
    )
    above_count = _run(["run", "tests/ui/test_x.py"], repo, {**env, "UI_REVIEW_MAX_RUNS": str(LIMIT_JUST_ABOVE_THE_COUNT)})
    at_count = _run(["run", "tests/ui/test_x.py"], repo, {**env, "UI_REVIEW_MAX_RUNS": str(RUNS_OF_THE_PYTHON_UNDER_TEST)})
    assert above_count.returncode == 0, above_count.stderr
    assert "fake-python" in above_count.stdout
    assert at_count.returncode != 0
    assert "fake-python" not in at_count.stdout


def test_run_pattern_counts_runs_of_a_python_path_with_regex_special_characters(tmp_path):
    repo = _make_repo(tmp_path)
    special_dir = tmp_path / REGEX_SPECIAL_DIRECTORY_NAME
    special_dir.mkdir()
    special_python = _executable(special_dir / "python", FAKE_PYTHON_BODY)
    env = _env(tmp_path, running=0, UI_REVIEW_PW_PYTHON=str(special_python))
    Path(env["FAKE_PS_FILE"]).write_text(
        "".join(f"{100 + n} {special_python} -m pytest -m ui tests/ui/test_{n}.py\n" for n in range(3)),
        encoding="utf-8",
    )
    result = _run(["run", "tests/ui/test_x.py"], repo, env)
    assert result.returncode != 0
    assert "fake-python" not in result.stdout
