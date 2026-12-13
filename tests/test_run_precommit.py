"""Tests for completion checks; Git and pre-commit are never executed."""

from __future__ import annotations

import ast
import importlib.util
import runpy
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import call, patch

import pytest

_HOOK_PATH = (
    Path(__file__).resolve().parents[1] / ".agents" / "hooks" / "run_precommit.py"
)
_HOOK_SPEC = importlib.util.spec_from_file_location("run_precommit", _HOOK_PATH)
assert _HOOK_SPEC is not None
assert _HOOK_SPEC.loader is not None
hook = importlib.util.module_from_spec(_HOOK_SPEC)
_HOOK_SPEC.loader.exec_module(hook)


def test_changed_files(tmp_path: Path) -> None:
    """Combine staged, unstaged, and untracked paths without duplicates or missing files."""
    names = [
        "staged.py",
        "unstaged.py",
        "untracked.py",
        "with spaces.py",
        "with\nnewline.py",
    ]
    for name in names:
        (tmp_path / name).touch()
    (tmp_path / "directory").mkdir()
    outputs = [
        b"staged.py\0with spaces.py\0with\nnewline.py\0deleted.py\0",
        b"unstaged.py\0untracked.py\0staged.py\0directory\0deleted.py\0",
    ]
    with patch.object(hook.subprocess, "check_output", side_effect=outputs) as command:
        assert hook._changed_files(tmp_path) == sorted(names)
    assert command.call_args_list == [
        call(
            ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z"],
            cwd=tmp_path,
        ),
        call(
            ["git", "ls-files", "--modified", "--others", "--exclude-standard", "-z"],
            cwd=tmp_path,
        ),
    ]


@pytest.mark.parametrize("failing_command", [0, 1])
def test_changed_files_git_failure(tmp_path: Path, failing_command: int) -> None:
    """Propagate either Git failure rather than treating it as a clean tree."""
    failure = subprocess.CalledProcessError(128, ["git"])
    with (
        patch.object(
            hook.subprocess,
            "check_output",
            side_effect=[b""] * failing_command + [failure],
        ) as command,
        pytest.raises(subprocess.CalledProcessError) as raised,
    ):
        hook._changed_files(tmp_path)
    assert raised.value is failure
    assert command.call_count == failing_command + 1


@pytest.mark.parametrize("returncode", [0, 1, 2])
def test_run_precommit(returncode: int) -> None:
    """Check changed files, preserve the exit status, and send diagnostics to stderr."""
    root = _HOOK_PATH.resolve().parents[2]
    files = ["changed.py", "with spaces.py"]
    with (
        patch.object(hook, "_changed_files", return_value=files) as changed,
        patch.object(
            hook.subprocess, "run", return_value=SimpleNamespace(returncode=returncode)
        ) as command,
    ):
        assert hook._run_precommit() == returncode
    changed.assert_called_once_with(root)
    command.assert_called_once_with(
        [str(root / ".venv" / "bin" / "pre-commit"), "run", "--files", *files],
        cwd=root,
        check=False,
        stdout=sys.stderr,
    )


def test_run_precommit_clean_tree() -> None:
    """Skip pre-commit when both Git queries find no changed files."""
    with (
        patch.object(hook.subprocess, "check_output", return_value=b""),
        patch.object(hook.subprocess, "run") as command,
    ):
        assert hook._run_precommit() == 0
    command.assert_not_called()


def test_run_precommit_cli() -> None:
    """Forward the check's exit status without reading stdin or parsing arguments."""
    with (
        patch.object(hook.subprocess, "check_output", return_value=b"changed.py\0"),
        patch.object(Path, "is_file", return_value=True),
        patch.object(
            hook.subprocess, "run", return_value=SimpleNamespace(returncode=2)
        ),
        pytest.raises(SystemExit) as stopped,
    ):
        runpy.run_path(str(_HOOK_PATH), run_name="__main__")
    assert stopped.value.code == 2


@pytest.mark.parametrize("source_path", [_HOOK_PATH, Path(__file__)])
def test_python_310_syntax(source_path: Path) -> None:
    """Keep the hook and its tests parseable on Python 3.10."""
    ast.parse(
        source_path.read_text(), filename=str(source_path), feature_version=(3, 10)
    )
