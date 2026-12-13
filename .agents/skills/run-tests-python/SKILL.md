---
name: run-tests-python
description: Run targeted Nox tests on the newest supported Python without a coverage gate.
---

# Run Python Tests

- Delegate targeted tests and related fixes to a subagent when available.

- Run commands from the repository root.

- Use the `tests_newest` Nox session (newest supported Python only). Do not run the full Python matrix or the
    lowest/highest dependency sessions for routine targeted checks:

    ```bash
    bash .agents/run_validation.sh . uv run nox -s tests_newest -- tests/<package>_tests/test_<module>.py
    ```

- Narrow further with `::test_<name>` or `-k <expression>` when useful. Targeted runs skip coverage collection and the
    `fail_under` gate; full-suite CI still enforces coverage.

- Successful logs are deleted automatically. On failure, inspect relevant excerpts from the reported `.agent-tmp/` log
    and delete it once done.

- For completion-hook changes, target `tests/test_run_precommit.py` with the same `tests_newest` session.

- Return commands, pass/fail counts, brief fixes, and unresolved blockers. Do not claim untested Python or dependency
    versions passed.
