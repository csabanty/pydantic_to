# Contributing

Thanks for your interest in the project. All contributions are welcome. Forking is permitted under the
[MIT License](%7B%7B.RepositoryURL%7D%7D/blob/main/LICENSE) and encouraged, as timely responses to requests cannot be
guaranteed.

<!-- markdownlint-disable MD033 -->

<!-- Disable to use HTML. -->

## How to Report a Bug

- Open a new <a href="https://github.com/csabanty/pydantic_to/issues/new?template=bug_report.yml">Bug Report</a> issue.

## How to Suggest Improvements

- Open a new <a href="https://github.com/csabanty/pydantic_to/issues/new?template=feature_request.yml">Feature
    Request</a> issue.

## How to Contribute Code

- Opening a bug report or issue is preferred but not required.
- Development setup is documented in the [README](%7B%7B.RepositoryURL%7D%7D/blob/main/README.md#development). Make sure
    to install the pre-commit hooks.
- Coding style and standards are documented in [AGENTS.md](%7B%7B.RepositoryURL%7D%7D/blob/main/AGENTS.md). Automated
    checks are configured in [.pre-commit-config.yaml](%7B%7B.RepositoryURL%7D%7D/blob/main/.pre-commit-config.yaml).
- Key points include:
    - Test extensively.
    - Be consistent.
    - Document thoroughly.
- Before opening a pull request, ensure:
    - Tests are added or updated for changed behavior.
    - `uv run pre-commit run --all-files` and `uv run nox` complete successfully.
    - [docs](%7B%7B.RepositoryURL%7D%7D/tree/main/docs/) and
        [CHANGELOG.md](%7B%7B.RepositoryURL%7D%7D/blob/main/CHANGELOG.md) are updated, if relevant.
- Open a new <a href="https://github.com/csabanty/pydantic_to/compare">Pull Request</a>.

<!-- markdownlint-enable MD033 -->
