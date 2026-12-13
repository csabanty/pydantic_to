"""Exercise validation logging with fake shell commands, never real validation tools."""

from __future__ import annotations

import ast
import re
import shutil
import stat
import subprocess
from pathlib import Path

import pytest

_RUNNER_PATH = Path(__file__).resolve().parents[1] / ".agents" / "run_validation.sh"


def _build_repository(tmp_path: Path) -> Path:
    """Copy the helper into an isolated repository with spaces in its path."""
    repository = tmp_path / "example repository"
    (repository / ".agents").mkdir(parents=True)
    shutil.copyfile(_RUNNER_PATH, repository / ".agents" / "run_validation.sh")
    (repository / "working directory").mkdir()
    return repository


def _invoke_validation(
    repository: Path, *arguments: str
) -> subprocess.CompletedProcess[str]:
    """Run only the copied helper and caller-provided fake shell commands."""
    return subprocess.run(
        ["bash", str(repository / ".agents" / "run_validation.sh"), *arguments],
        capture_output=True,
        check=False,
        cwd=repository.parent,
        text=True,
    )


def _read_failure_log(
    repository: Path,
    completed: subprocess.CompletedProcess[str],
) -> tuple[Path, str, int]:
    """Check the exact failure status output and remove its private log after reading it."""
    status = f"FAIL (exit {completed.returncode})"
    expected_dir = (repository / ".agent-tmp").resolve()
    matched = re.fullmatch(
        re.escape(status)
        + r": ("
        + re.escape(str(expected_dir))
        + r"/agentv_\d{6}_\d{6}_[A-Za-z0-9]+)\n",
        completed.stderr,
    )
    assert matched is not None
    assert completed.stdout == ""
    log_path = Path(matched.group(1))
    try:
        return log_path, log_path.read_text(), stat.S_IMODE(log_path.stat().st_mode)
    finally:
        log_path.unlink()


def test_run_validation_success_deletes_log(tmp_path: Path) -> None:
    """Print PASS and remove the temporary log file when the command succeeds."""
    repository = _build_repository(tmp_path)
    fake_command = repository / "fake command.sh"
    fake_command.write_text(
        'printf "standard output\\n"\nprintf "standard error\\n" >&2\nexit 0\n'
    )

    completed = _invoke_validation(repository, ".", "bash", str(fake_command))

    assert completed.returncode == 0
    assert completed.stdout == "PASS\n"
    assert completed.stderr == ""
    assert list((repository / ".agent-tmp").iterdir()) == []


@pytest.mark.parametrize("exit_status", [1, 2, 37, 127])
def test_run_validation_failure_status_and_output(
    tmp_path: Path, exit_status: int
) -> None:
    """Capture both output streams and preserve failing exit statuses in a private log."""
    repository = _build_repository(tmp_path)
    fake_command = repository / "fake command.sh"
    fake_command.write_text(
        'printf "standard output\\n"\nprintf "standard error\\n" >&2\nexit "$1"\n'
    )

    completed = _invoke_validation(
        repository, ".", "bash", str(fake_command), str(exit_status)
    )

    assert completed.returncode == exit_status
    _, contents, mode = _read_failure_log(repository, completed)
    assert contents == "standard output\nstandard error\n"
    assert mode == 0o600


def test_run_validation_literal_arguments_and_directory(tmp_path: Path) -> None:
    """Keep shell syntax literal and select the directory relative to the helper's repository."""
    repository = _build_repository(tmp_path)
    captured = repository / "captured.txt"
    fake_command = repository / "fake command.sh"
    fake_command.write_text(
        '{ pwd -P; printf "<%s>\\n" "$@"; } > "' + str(captured) + '"\n'
    )
    arguments = (
        "with spaces",
        "$(touch injected)",
        "`touch injected`",
        "; touch injected",
        "*",
        "",
        "a\nb",
    )

    completed = _invoke_validation(
        repository, "working directory", "bash", str(fake_command), *arguments
    )

    assert completed.returncode == 0
    assert completed.stdout == "PASS\n"
    assert completed.stderr == ""
    assert list((repository / ".agent-tmp").iterdir()) == []
    assert captured.read_text() == str(
        (repository / "working directory").resolve()
    ) + "\n" + "".join(f"<{argument}>\n" for argument in arguments)
    assert not (repository / "working directory" / "injected").exists()


def test_run_validation_unique_logs(tmp_path: Path) -> None:
    """Give repeated failing invocations different private log files."""
    repository = _build_repository(tmp_path)
    first = _invoke_validation(repository, ".", "bash", "-c", "exit 1")
    second = _invoke_validation(repository, ".", "bash", "-c", "exit 1")

    first_path, first_contents, first_mode = _read_failure_log(repository, first)
    second_path, second_contents, second_mode = _read_failure_log(repository, second)
    assert first.returncode == second.returncode == 1
    assert first_path != second_path
    assert (first_contents, second_contents, first_mode, second_mode) == (
        "",
        "",
        0o600,
        0o600,
    )


@pytest.mark.parametrize("arguments", [(), (".",)])
def test_run_validation_usage(tmp_path: Path, arguments: tuple[str, ...]) -> None:
    """Reject missing directory or command arguments before creating a log."""
    completed = _invoke_validation(_build_repository(tmp_path), *arguments)

    assert completed.returncode == 2
    assert completed.stdout == ""
    assert (
        completed.stderr
        == "Usage: bash .agents/run_validation.sh <repo-relative-directory> <command> [args...]\n"
    )


@pytest.mark.parametrize("directory", ["missing", "not a directory"])
def test_run_validation_invalid_directory(tmp_path: Path, directory: str) -> None:
    """Fail before executing a command when the requested working directory is invalid."""
    repository = _build_repository(tmp_path)
    (repository / "not a directory").touch()
    marker = repository / "executed"

    completed = _invoke_validation(repository, directory, "touch", str(marker))

    assert completed.returncode == 1
    assert completed.stdout == ""
    diagnostic = re.sub(r": line \d+: ", ": ", completed.stderr)
    assert diagnostic == (
        f"{repository}/.agents/run_validation.sh: cd: {repository}/{directory}: "
        + ("No such file or directory" if directory == "missing" else "Not a directory")
        + "\n"
    )
    assert not marker.exists()


@pytest.mark.parametrize(
    "directory", ["..", "../example repository sibling", "outside link"]
)
def test_run_validation_rejects_directory_escape(
    tmp_path: Path, directory: str
) -> None:
    """Reject parent traversal, sibling prefix collisions, and symlinks outside the repository."""
    repository = _build_repository(tmp_path)
    sibling = tmp_path / "example repository sibling"
    sibling.mkdir()
    (repository / "outside link").symlink_to(sibling, target_is_directory=True)
    marker = repository / "executed"

    completed = _invoke_validation(repository, directory, "touch", str(marker))

    assert completed.returncode == 2
    assert completed.stdout == ""
    assert (
        completed.stderr
        == "Validation working directory must be inside the repository.\n"
    )
    assert not marker.exists()


def test_run_validation_missing_executable(tmp_path: Path) -> None:
    """Report a nonexistent command through a private failure log with shell status 127."""
    repository = _build_repository(tmp_path)
    missing_command = "agent-validation-command-that-does-not-exist"

    completed = _invoke_validation(repository, ".", missing_command)

    assert completed.returncode == 127
    _, contents, mode = _read_failure_log(repository, completed)
    diagnostic = re.sub(r": line \d+: ", ": ", contents)
    assert (
        diagnostic
        == f"{repository}/.agents/run_validation.sh: {missing_command}: command not found\n"
    )
    assert mode == 0o600


def test_run_validation_python_310_syntax() -> None:
    """Keep the public helper tests parseable on Python 3.10."""
    ast.parse(Path(__file__).read_text(), filename=__file__, feature_version=(3, 10))
