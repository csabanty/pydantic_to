# Python Testing Instructions

These instructions supplement the repository-root `AGENTS.md`.

## Important Testing Notes

- Emulate existing test setup and reusable fixtures for comparable behavior.

## Python Testing

- Follow existing coverage patterns for public behavior, errors, and boundaries.
- Usually avoid direct tests for private or protected methods. However, ensure they are covered by other tests.
- Try to avoid repetitive setup. If a pattern is occurring again and again, add a protected helper function and use it.
- Tests should avoid excessive inline comments. 1 comment per test line is too much.

## Python Testing - How to Run

- Use [run-tests-python](.agents/skills/run-tests-python/SKILL.md) for running tests.
- Use [add-dependencies-python](.agents/skills/add-dependencies-python/SKILL.md) if any external dependencies are
    needed.

## Python Testing - Assertions

- Emulate existing precise assertions and deterministic treatment of time and randomness.
- Do not use pytest.approx. Precise, comprehensive assertions are better in all cases.
- Do not import constants from source packages for test assertions unless it's a complicated object to construct.
    Instead, duplicate the string or int inline. This helps catch potential regressions with real constants.

## Python Testing - Naming/File Structure

- Follow the naming and package structure of nearby tests and their corresponding source modules.
- Please usually avoid splitting tests for 1 file into multiple files.

## Python Testing - Fixture Structure

- Emulate existing fixture modules and share repeated setup using the same conventions.

## Python Testing - DTO Fixtures

- Follow existing data-model factories and representative sample values without adding dependencies just for fixtures.
- Avoid directly initializing a DTO directly in a `test_*.py` file. The DTO should almost always use a test factory.

## Python Testing - Class Fixtures

- Emulate existing construction and cleanup patterns for the class under test.
- Avoid using the @contextmanager decorator for `yield_fixture*` methods as some IDEs cannot trace usages.
- Avoid directly initializing a class directly in a `test_*.py` file. The class should almost always use a test factory.

## Python Testing - Function Fixtures

- Follow existing helpers for function inputs and external collaborators.

## Python Testing - Pytest Fixtures

- Generally avoid all pytest fixtures besides file/system fixtures like tmp_path, caplog, and capsys.
- Similarly avoid custom pytest fixtures defined in `conftest.py`. Prefer fixtures that can be directly traced via
    import.
- Avoid pytest fixture "autouse". Explicit is better than implicit, even if means repeating the fixture as an arg.
- Similarly avoid `setup_function` or `teardown_function`so a test is more traceable and readable.

## Python Testing - Patching

- Follow existing isolation and patching patterns, keeping tests independent of live services and user environments.

## Python Testing - Typing

- Emulate existing test annotations and docstrings, following the configured type and lint checks.
