---
name: add-dependencies-python
description: Maintain minimal runtime dependencies, broad supported ranges, and reproducible Python development tooling.
---

# Add Python Dependencies

## Delegation

Delegate dependency changes and validation to a subagent when available.

## Version Selection

- Prefer the standard library or an existing dependency. Add a dependency only when the requested behavior warrants it.
- Verify stable versions and Python requirements against the official registry or upstream release notes.
- Preserve support for every Python version declared in `project.requires-python`.
- Use the lowest dependency version that provides required behavior as the runtime minimum. Preserve support for
    existing dependency ranges, and avoid speculative upper bounds or exact runtime pins.
- Keep development tools exactly pinned in `[dependency-groups].dev`, respecting existing compatibility markers. If a
    latest release drops a supported interpreter, use the newest compatible stable release and explain the constraint.

## Repository Workflow

1. Update `[project].dependencies` for runtime requirements or `[dependency-groups].dev` for development-only tools.
    Follow existing ordering and optional dependency patterns. Keep development tools out of published runtime
    requirements.
1. Run `uv lock`, then `uv sync --locked`. Do not edit the lockfile by hand or upgrade unrelated dependencies.
1. Use [run-tests-python](../run-tests-python/SKILL.md) for affected tests. When dependency ranges change, also run
    `tests_lowest_deps` and `tests_highest_deps`. Check the supported Python matrix when dependency Python requirements
    change.
1. Run `bash .agents/run_validation.sh . .venv/bin/pre-commit run --files pyproject.toml uv.lock` and include any other
    changed files. Successful logs are deleted automatically; inspect relevant excerpts from the reported `.agent-tmp/`
    log on failure and delete it once done.
1. Document user-visible compatibility changes following existing changelog entries. Report changed ranges, validation,
    and blockers.
