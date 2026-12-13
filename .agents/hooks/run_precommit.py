"""Run basic completion checks on changed files without session tracking."""

from __future__ import annotations

import os
import subprocess  # nosec B404 - fixed local pre-commit command, without a shell.
import sys
from pathlib import Path


def _changed_files(root: Path) -> list[str]:
    """Find staged, unstaged, and untracked files that still exist."""
    commands = (
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z"],
        ["git", "ls-files", "--modified", "--others", "--exclude-standard", "-z"],
    )
    paths: set[str] = set()
    for command in commands:
        output = subprocess.check_output(command, cwd=root)  # nosec B603 B607 - fixed Git arguments, no shell.
        paths.update(os.fsdecode(path) for path in output.split(b"\0") if path)

    return sorted(path for path in paths if (root / path).is_file())


def _run_precommit() -> int:
    """Check changed files and forward diagnostics to the agent's error output."""
    root = Path(__file__).resolve().parents[2]
    files = _changed_files(root)
    if not files:
        return 0

    return subprocess.run(  # nosec B603 - fixed repository virtualenv binary and arguments.
        [str(root / ".venv" / "bin" / "pre-commit"), "run", "--files", *files],
        cwd=root,
        check=False,
        stdout=sys.stderr,
    ).returncode


if __name__ == "__main__":
    raise SystemExit(_run_precommit())
