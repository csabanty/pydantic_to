"""Nox sessions for local development and CI."""

from __future__ import annotations

import json
import os
import shutil
import subprocess  # nosec B404 - no security risk since it only runs trusted uv CLI calls with fixed argv
import traceback
from pathlib import Path

import nox

_MYPY_SOURCE_ARGS = ("src",)
_MYPY_TEST_ARGS = (
    # most pytest decorators were triggering allow-untyped-decorators
    # error: Untyped decorator makes function "test_unsigned_int_fields" untyped  [misc]
    "--allow-untyped-decorators",
    # Tests assert void methods still return None (`assert foo() is None` / `returned = foo()`).
    # func-returns-value would forbid using a -> None result, but that assertion is the point:
    # if the method later returns a real value, the test fails and must be updated.
    "--disable-error-code=func-returns-value",
    # polyfactory kept triggering allow-subclassing-any
    # error: Class cannot subclass value of type "Any"  [misc]
    "--allow-subclassing-any",
    # some places return any like: polyfactory build + some fixture code. still avoid any in tests if you can!
    # error: Returning Any from function declared to return "ApiRequest"  [no-any-return]
    "--no-warn-return-any",
    "tests",
)
_PYPROJECT = nox.project.load_toml("pyproject.toml")
# Inclusive major matrix from the library manifest (oldest..newest).
# Keep Go placeholders inside strings so this file stays valid Python for pre-commit AST hooks.
# Split via a name binding so Ruff SIM905 does not collapse the templated constant.
_PYTHON_VERSIONS_RAW = "3.10 3.11 3.12 3.13 3.14 3.15"
_PYTHON_VERSIONS = _PYTHON_VERSIONS_RAW.split()
_PYTHON_NEWEST = "3.15"
_PYTHON_OLDEST = "3.10"

nox.options.sessions = (
    "lint",
    "typing",
    "tests",
    "tests_lowest_deps",
    "tests_highest_deps",
    "docs",
    "build",
    "smoke",
    "audit",
)

nox.options.default_venv_backend = "uv"
# error_on_external_run makes session.run() fail if the binary came from the host PATH instead of the session venv,
# so CI cannot silently pick up a different host copy of a tool.
nox.options.error_on_external_run = True
nox.options.error_on_missing_interpreters = True
# Prefer fresh venvs (reuse_venv="no"). Locally we reuse anyway so macOS/uv does not fail mid-clear with:
#   failed to remove directory `.../.nox/build/lib`: Directory not empty (os error 66)
# Hosted runs must never reuse: workflows pass --reuse-venv=never, and CI/READTHEDOCS also force "no" here.
# Plain local `uv run nox` needs no extra flag.
nox.options.reuse_venv = (
    "no" if os.environ.get("CI") or os.environ.get("READTHEDOCS") else "yes"
)


def _install_project_with_dev(session: nox.Session) -> None:
    """Install the project plus the PEP 735 dev dependency group."""
    _warn_stale_python(session)
    session.install(".", *nox.project.dependency_groups(_PYPROJECT, "dev"))


def _remove_dist_directory(session: nox.Session) -> None:
    """Delete dist/ before building so stale artifacts cannot contaminate checks."""
    dist = Path(__file__).resolve().parent / "dist"
    if not dist.exists():
        return

    if not dist.is_dir():
        session.error(f"Refusing to remove non-directory dist path: {dist}")

    shutil.rmtree(dist)


def _run_pytest(session: nox.Session) -> None:
    """Run the unit test suite.

    Full-suite runs (no posargs) collect branch coverage and enforce fail_under.
    Targeted posargs runs skip coverage so a single file cannot trip the global gate.
    """
    pytest_args = list(session.posargs)
    if not pytest_args:
        pytest_args = [
            "--cov",
            "--cov-branch",
            "--cov-report=term-missing",
        ]

    session.run("pytest", *pytest_args)


def _warn_stale_python(session: nox.Session) -> None:
    """Warn when the session interpreter is behind the newest uv-managed patch for its major.minor."""
    try:
        current = session.run(
            "python",
            "-c",
            "import platform; print(platform.python_version())",
            silent=True,
        )
        if not isinstance(current, str):
            session.warn(
                "Failed to check whether the session Python patch is stale: "
                f"expected python -c stdout as str, got {type(current)!r}"
            )
            return

        current = current.strip()
        minor = ".".join(current.split(".")[:2])
        result = subprocess.run(  # nosec: B603, B607 - trusted uv CLI with fixed argv
            ["uv", "python", "list", minor, "--output-format=json"],
            capture_output=True,
            text=True,
            check=True,
        )
        versions = json.loads(result.stdout)
        latest_patch = max(v["version_parts"]["patch"] for v in versions)
        latest = f"{minor}.{latest_patch}"

        if current != latest:
            session.warn(
                f"Python {current} is outdated; "
                f"latest available: {latest}. "
                f"Run: uv python upgrade {minor}"
            )
    except Exception:  # noqa: BLE001 - best-effort warn-only; any failure mode must not fail the session
        session.warn(
            "Failed to check whether the session Python patch is stale:\n"
            f"{traceback.format_exc()}"
        )


@nox.session()
def lint(session: nox.Session) -> None:
    """Run formatting and lint checks on project Python only."""
    _install_project_with_dev(session)
    session.run("ruff", "format", "--check", "src", "tests", "noxfile.py")
    session.run("ruff", "check", "src", "tests", "noxfile.py")


@nox.session()
def typing(session: nox.Session) -> None:
    """Run strict static typing with narrow test-only exceptions."""
    _install_project_with_dev(session)
    session.run("mypy", *_MYPY_SOURCE_ARGS)
    session.run("mypy", *_MYPY_TEST_ARGS)


@nox.session(python=_PYTHON_VERSIONS)
def tests(session: nox.Session) -> None:
    """Run tests on every supported Python major with default (highest) resolution."""
    _install_project_with_dev(session)
    _run_pytest(session)

    # Publish one representative report; dependency compatibility sessions must not overwrite it.
    # Skip when posargs select a subset: those runs do not collect coverage.
    if session.python == _PYTHON_NEWEST and not session.posargs:
        session.run("coverage", "json", "-o", "coverage.json")


# Agent/local fast path: tracks _PYTHON_NEWEST so skill docs never hardcode a version.
# Not listed in nox.options.sessions; full `nox` / CI keep using the matrix `tests` session.
@nox.session(python=_PYTHON_NEWEST)
def tests_newest(session: nox.Session) -> None:
    """Run tests on the newest supported Python only."""
    _install_project_with_dev(session)
    _run_pytest(session)


@nox.session(python=_PYTHON_OLDEST)
def tests_lowest_deps(session: nox.Session) -> None:
    """Run tests on the oldest Python with the lowest allowed direct dependency versions."""
    _warn_stale_python(session)
    session.install(
        "--resolution=lowest-direct",
        ".",
        *nox.project.dependency_groups(_PYPROJECT, "dev"),
    )
    _run_pytest(session)


@nox.session(python=_PYTHON_NEWEST)
def tests_highest_deps(session: nox.Session) -> None:
    """Run tests on the newest Python with the highest allowed dependency versions."""
    _warn_stale_python(session)
    session.install(
        "--upgrade",
        ".",
        *nox.project.dependency_groups(_PYPROJECT, "dev"),
    )
    _run_pytest(session)


# Zensical requires Python>=3.11; run docs on the newest matrix Python so 3.10 envs stay installable.
@nox.session(python=_PYTHON_NEWEST)
def docs(session: nox.Session) -> None:
    """Build documentation strictly."""
    _install_project_with_dev(session)
    session.run("zensical", "build", "--clean", "--strict")


@nox.session()
def build(session: nox.Session) -> None:
    """Build and inspect wheel and source distributions."""
    _install_project_with_dev(session)
    session.run("validate-pyproject", "pyproject.toml")
    # Builds its own sdist and diffs contents against git (local only; fine for private repos); run before we wipe dist/.
    session.run("check-sdist", "--inject-junk")
    _remove_dist_directory(session)
    session.run("python", "-m", "build")
    distributions = [str(path) for path in Path("dist").glob("*")]
    if not distributions:
        session.error("No distributions were built")
    wheels = [str(path) for path in Path("dist").glob("*.whl")]
    if not wheels:
        session.error("No wheels were built")
    session.run("check-wheel-contents", *wheels)
    session.run("pydistcheck", *distributions)
    session.run("twine", "check", "--strict", *distributions)


@nox.session(requires=["build"])
def smoke(session: nox.Session) -> None:
    """Install the built wheel and import every public package."""
    _warn_stale_python(session)
    wheels = [str(path) for path in Path("dist").glob("*.whl")]
    if len(wheels) != 1:
        session.error(f"Expected one wheel, found {wheels!r}")
    session.install(wheels[0])
    session.run(
        "python",
        "-c",
        "import pydantic_to",
    )


# pip-audit (and its transitive filelock) is gated to Python>=3.11 in the dev group.
@nox.session(python=_PYTHON_NEWEST)
def audit(session: nox.Session) -> None:
    """Scan installed dependencies for known vulnerabilities."""
    _install_project_with_dev(session)
    session.run("pip-audit")
