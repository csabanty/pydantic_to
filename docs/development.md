# Development

## Development: Setup Environment

Install [uv](https://github.com/astral-sh/uv) if needed.

```bash
uv sync --locked
uv run pre-commit install
```

## Development: Run Pre-Commit

```bash
uv run pre-commit run --all-files
```

## Development: Run Linting, Tests, Doc Generation, Build, Auditing, etc.

```bash
uv run nox
```

## Development: Run Tests

```bash
uv run nox -s tests
```

## Development: Generate API Docs

```bash
uv run nox -s docs
```

## Development: Generate "Supported Types" Docs

```bash
PYTHONPATH=tests uv run python -m pydantic_to_fixtures.generate_supported_types_docs \
    --output docs/supported_types.md \
    --readme README.md
```

## Development: Run Docs Server

```bash
uv run zensical serve
```
