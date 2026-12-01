# pydantic_to

<!-- Badges use HTML so mdformat cannot URL-encode Go template placeholders inside Markdown links. -->

<!-- markdownlint-disable MD033 -->

<p>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/csabanty/pydantic_to/actions/workflows/ci.yml/badge.svg"></a>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/codeql.yml"><img alt="CodeQL" src="https://github.com/csabanty/pydantic_to/actions/workflows/codeql.yml/badge.svg"></a>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/docs.yml"><img alt="Documentation" src="https://github.com/csabanty/pydantic_to/actions/workflows/docs.yml/badge.svg"></a>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/gitleaks.yml"><img alt="Gitleaks" src="https://github.com/csabanty/pydantic_to/actions/workflows/gitleaks.yml/badge.svg"></a>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/scorecard.yml"><img alt="OpenSSF Scorecard" src="https://github.com/csabanty/pydantic_to/actions/workflows/scorecard.yml/badge.svg"></a>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/zizmor.yml"><img alt="zizmor" src="https://github.com/csabanty/pydantic_to/actions/workflows/zizmor.yml/badge.svg"></a>
<a href="https://pypi.org/project/pydantic-to/"><img alt="PyPI" src="https://img.shields.io/pypi/v/pydantic-to.svg"></a>
<a href="https://pypi.org/project/pydantic-to/"><img alt="Python Versions" src="https://img.shields.io/pypi/pyversions/pydantic-to.svg"></a>
<a href="https://opensource.org/licenses/MIT"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-yellow.svg"></a>
</p>
<!-- markdownlint-enable MD033 -->

Convert Pydantic models to TypeScript schemas and Elasticsearch mappings.

`pydantic_to` supports:

- Pydantic Model to Elasticsearch Mappings and Constants
- Pydantic Model to TypeScript Interfaces and Constants
- Python Dataclass to Elasticsearch Mappings and Constants
- Python Dataclass to TypeScript Interfaces and Constants
- Python Enum to Elasticsearch Constants
- Python Enum to TypeScript Constants

## Why?

Define each shape once. Stop hand-keeping matching TypeScript types and Elasticsearch mappings in sync.

## Limitations

- Elasticsearch and TypeScript outputs only
- No live Elasticsearch push or cluster sync
- No relational database schemas or ORMs
- No schema migrations

## Installation Requirements

- Python >=3.10
- Pydantic 2.12+ (2.14+ on Python 3.14+)

## Installation

Pick one:

### pip

```bash
pip install pydantic-to
```

### uv

```bash
uv add pydantic-to
```

## Quick Start

This example generates Elasticsearch mappings/constants and TypeScript mappings/constants for a Company model.

```python
from pathlib import Path
from pydantic import BaseModel
from pydantic_to import PydanticToFileConfig, PydanticToOutputType, PydanticToRunner

class Company(BaseModel):
    name: str
    employee_count: int

c = PydanticToFileConfig(file_name="company", models=(Company,),)
output_dir = Path("/Users/me/my_project/schemas/")

# Generates /Users/me/my_project/schemas/elastic_schemas_company.py
# Generates /Users/me/my_project/schemas/elastic_constants_company.py
PydanticToRunner().write_schemas_and_constants((c,), output_dir, PydanticToOutputType.ELASTIC)

# Generates /Users/me/my_project/schemas/typescript_schemas_company.ts
# Generates /Users/me/my_project/schemas/typescript_constants_company.ts
PydanticToRunner().write_schemas_and_constants((c,), output_dir, PydanticToOutputType.TYPESCRIPT)
```

## More Examples

- [Excessive Elasticsearch Demo](src/pydantic_to_demo/cmd/gen_excessive_demo_elastic_schemas.py)
- [Excessive TypeScript Demo](src/pydantic_to_demo/cmd/gen_excessive_demo_typescript_schemas.py)
- [Simple Elasticsearch Demo](src/pydantic_to_demo/cmd/gen_simple_demo_elastic_schemas.py)
- [Simple TypeScript Demo](src/pydantic_to_demo/cmd/gen_simple_demo_typescript_schemas.py)

## Development

### Development: Setup Environment

Install [uv](https://github.com/astral-sh/uv) if needed.

```bash
uv sync --locked
uv run pre-commit install
```

### Development: Run Pre-Commit

```bash
uv run pre-commit run --all-files
```

### Development: Run Linting, Tests, Doc Generation, Build, and Auditing

```bash
uv run nox
```

### Development: Run Tests

```bash
uv run nox -s tests
```

### Development: Run Docs Server

```bash
uv run zensical serve
```

## License

MIT
