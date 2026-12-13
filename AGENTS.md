# AGENTS.md

## Overall Rules

- Produce reliable, readable, well-tested code.
- Be consistent. Consistency is important. Use nearby source and tests as the reference for conventions.
- Prefer explicit code rather than implicit code.
- Please do not randomly delete or overwrite comments/files unrelated to your prompt. Inline comments provide valuable
    context and history.

## About the Project

- This is an open-source, public Python library. Use best practices for a public, open-source library.
- Keep contributed code, documentation, and configuration self-contained and suitable for public distribution.
- Try to keep required/non-dev external dependencies minimal to increase compatability.
- Try to support as wide of a range of Python and dependency versions as possible.
- `pydantic_to` is an infrequently run developer utility so performance is important, but not critical.

## Agent Skills

- Use [run-tests-python](.agents/skills/run-tests-python/SKILL.md) for running tests.
- Use [add-dependencies-python](.agents/skills/add-dependencies-python/SKILL.md) if any external dependencies are
    needed.

## Validating Your Work

- Do not write output or temporary commands to `/tmp` or anywhere else outside the workspace. Instead, read, write, and
    delete from `$REPO_ROOT/.agent-tmp/` to keep activity limited to the workspace.
- Delete any temporary files or failed validation logs in `$REPO_ROOT/.agent-tmp/` once you are done with them.

## Validating Your Work: Test Coverage

- Testing is extremely important. Prefer excessive test coverage.
- Emulate existing tests for public behavior, failure cases, and boundary conditions.
- Preserve the configured coverage requirements.
- Read the nested `tests/AGENTS.md` for more information.

## Validating Your Work: Test Running

- Use the testing skill to select focused tests.
- Delegate checks and fixes to a subagent when available; otherwise run them directly.
- Report unresolved failures and validation limitations accurately.

## Validating Your Work: Pre-Commit

- Agent completion hooks run targeted pre-commit checks on files changed. If a hook reports a failure, delegate fixing
    and rechecking to a subagent. If hooks or subagents are unavailable, run
    `bash .agents/run_validation.sh . .venv/bin/python .agents/hooks/run_precommit.py` yourself with a limit of 2
    attempts.
- Do not add pre-commit ignore rules.
- Try to avoid inline ignore lines for linting/pre-commit. For exceptions, follow the library's commenting standards.

## Validating Your Work: Command Approvals

- Creating, reading, and deleting task-generated temporary files and validation logs in `$REPO_ROOT/.agent-tmp/` are
    already authorized, including cleanup with `rm` using explicit file paths. Do not request confirmation for this
    cleanup. Preserve unrelated files and do not recursively delete the temporary directory.
- Keep the testing skills' commands and filters, passing their working directory as the runner's first argument. For
    example: `bash .agents/run_validation.sh . some_command`.
- Scoped approvals for the runner live in `.codex/rules/test-commands.rules`, `.claude/settings.json`,
    `.gemini/settings.json`, `.cursor/cli.json`, and `.cursor/permissions.json`. Approve only specific test and
    pre-commit prefixes through the runner, never arbitrary commands through it.

## General Style

- Emulate the style of existing code, documentation, and configuration.

## Code Style

- Follow nearby implementations and the configured formatters, linters, and type checker.

## Code Style: Ordering

- Emulate the ordering of imports, definitions, and members in comparable modules.

## Code Style: Naming

- Emulate established names for modules, public APIs, internal helpers, and test fixtures.
- Avoid vague method/class/variable names like execute, run, profile, matches, result, or Command. A unique, searchable
    name is preferred for shared/public/entrypoint names. Globally unique names make global search much easier.
- Generally avoid duplicate file names to make directory traversal easier.
- Avoid generic file names like routes.ts, utils.py, models.py, def main(), def run(), etc. Common names can make IDE
    traversal/search much more difficult.

## Code Style: Commenting

- Emulate existing docstrings and examples, keeping documentation simple and accurate for library users.
- Avoid complicated, industry-specific terminology or jargon in comments. Try to use simple, plain language if possible.

## Code Style: Commenting (Inline)

- Follow nearby code for explanatory comments and preserve relevant context when editing.
- Avoid useless inline comments like: `# loops over the list` above `for item in some_list:`.
- AGAIN: DO NOT RANDOMLY DELETE INLINE COMMENTS UNLESS THEY ARE DEFINITELY NO LONGER RELEVANT.

## Error Handling

- Emulate existing exception types, messages, and handling at API boundaries.
- Generally avoid exception handling like `try: some_code(); except Exception: pass`. Prefer targeted catch/excepts.
    Only catch/except all for risky, non-important components or to avoid crashes in long-running commands. And if you
    add a generic catch/except, add a comment explaining the practical reason why it was added.

## Error Avoidance

- Follow established validation patterns and surface development errors rather than hiding them.

## Dependency Updates

- Use the dependency skill.
- Prefer the standard library and existing dependencies over adding runtime dependencies.
- Keep published dependency ranges broad enough for downstream applications; exact pins belong in development tooling
    and lockfiles.
- Do not raise dependency minimums or add upper bounds without a demonstrated compatibility requirement.

## Data Structures

- Emulate the existing data models, collection choices, and immutability conventions.
- Avoid shorthand set/etc. operations like `a & b`. Use methods like `a.intersection(b)`.

## Security

- Follow existing secure defaults and contributor guidance.
- Keep credentials, private infrastructure details, and local paths out of published code and artifacts.

## Python Compatibility

- Support the full Python range declared by `project.requires-python` in `pyproject.toml`.
- Keep syntax, typing, standard-library APIs, and dependencies compatible with the oldest supported interpreter.
- Preserve the Python matrix in Nox and CI; do not raise the minimum version as a shortcut.

## Python Logging

- Keep library code quiet by default.
- Use only debug-level logging when needed, following existing logger patterns.
- Do not configure application logging, install handlers, or print diagnostics from library code.

## Python Code Style: Commenting (Docstrings)

- Emulate existing module, class, and function docstrings and their public usage examples.

## Python Imports

- Follow established import paths and package exports, preserving the documented public import surface.

## Python Libraries

- Follow existing standard-library and third-party usage, keeping new external requirements to a minimum.

## Python Data Structures

- Emulate existing Python models and collections without introducing dependencies solely for stylistic consistency.

## Classes/Inheritance

- Follow existing class organization, construction, and extension patterns.

## Python Typing

- Emulate the existing annotations and strict typing configuration using syntax supported by the full Python range.

## Python Function/Method Typing Choices

- Follow existing parameter types, return types, and positional or keyword argument conventions.

## Public API Compatibility

- Preserve public imports, typing information, documented behavior, and installable package contents.
- For public API or dependency changes, update relevant tests, documentation, and the changelog using existing examples.
