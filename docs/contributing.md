# Contributing

<!-- markdownlint-disable MD033 -->

<!-- Disable to use HTML. -->

Thanks for your interest in the project. All contributions are welcome. Forking is permitted under the
<a href="https://github.com/csabanty/pydantic_to/blob/main/LICENSE">MIT License</a> and encouraged, as timely responses
to requests cannot be guaranteed.

## How to Report a Bug

- Open a new <a href="https://github.com/csabanty/pydantic_to/issues/new?template=bug_report.yml">Bug Report</a> issue.

## How to Suggest Improvements

- Open a new <a href="https://github.com/csabanty/pydantic_to/issues/new?template=feature_request.yml">Feature
    Request</a> issue.

## How to Contribute Code

- Opening a bug report or issue is preferred but not required.
- Development setup is documented in the [Development Doc](development.md). Make sure to install the pre-commit hooks.
- Coding style and standards are documented in
    <a href="https://github.com/csabanty/pydantic_to/blob/main/AGENTS.md">AGENTS.md</a>. Automated checks are configured
    in <a href="https://github.com/csabanty/pydantic_to/blob/main/.pre-commit-config.yaml">.pre-commit-config.yaml</a>.
- Key points include:
    - Test extensively.
    - Be consistent.
    - Document thoroughly.
- Before opening a pull request, ensure:
    - Tests are added or updated for changed behavior.
    - `uv run pre-commit run --all-files` and `uv run nox` complete successfully.
    - [docs](index.md) and <a href="https://github.com/csabanty/pydantic_to/blob/main/CHANGELOG.md">CHANGELOG.md</a> are
        updated, if relevant.
- Open a new <a href="https://github.com/csabanty/pydantic_to/compare">Pull Request</a>.

<!-- markdownlint-enable MD033 -->
