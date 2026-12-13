<!-- markdownlint-disable-file MD041 -->

<!-- disable MD041 (just use the logo as a psuedo-h1) -->

<!-- markdownlint-disable MD033 -->

<!-- Disable to use HTML. -->

<table>
<tr>
    <td colspan="2" align="center">
        <br><br>
        <p>
            <img
                alt="pydantic_to Logo"
                src="https://raw.githubusercontent.com/csabanty/pydantic_to/main/docs/_img/pydantic_to_logo.png"
                width="500">
        </p>
        <br>
    </td>
</tr>
<tr>
<td>Package</td>
<td>
<a href="https://pypi.org/project/pydantic_to/"><img alt="PyPI" src="https://img.shields.io/pypi/v/pydantic_to.svg"></a>
<a href="https://pypi.org/project/pydantic_to/"><img alt="Python Versions" src="https://img.shields.io/pypi/pyversions/pydantic_to.svg"></a>
<a href="https://opensource.org/licenses/MIT"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-yellow.svg"></a>
</td>
</tr>
<tr>
<td>Quality</td>
<td>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/csabanty/pydantic_to/actions/workflows/ci.yml/badge.svg"></a>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/ci.yml"><img alt="Coverage" src="https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fcsabanty/pydantic_to%2Fcoverage%2Fcoverage.json&amp;query=%24.totals.percent_covered_display&amp;label=Test%20Coverage&amp;suffix=%25&amp;color=3BE15E"></a>
</td>
</tr>
<tr>
<td>Docs</td>
<td>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/docs.yml"><img alt="Docs" src="https://github.com/csabanty/pydantic_to/actions/workflows/docs.yml/badge.svg"></a>
</td>
</tr>
<tr>
<td>Security</td>
<td>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/codeql.yml"><img alt="CodeQL" src="https://github.com/csabanty/pydantic_to/actions/workflows/codeql.yml/badge.svg"></a>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/gitleaks.yml"><img alt="Gitleaks" src="https://github.com/csabanty/pydantic_to/actions/workflows/gitleaks.yml/badge.svg"></a>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/scorecard.yml"><img alt="OpenSSF Scorecard" src="https://github.com/csabanty/pydantic_to/actions/workflows/scorecard.yml/badge.svg"></a>
<a href="https://github.com/csabanty/pydantic_to/actions/workflows/zizmor.yml"><img alt="zizmor" src="https://github.com/csabanty/pydantic_to/actions/workflows/zizmor.yml/badge.svg"></a>
</td>
</tr>
</table>
<!-- markdownlint-enable MD033 -->

Convert Pydantic models, Python dataclasses, and TypedDicts to TypeScript interfaces, Elasticsearch mappings, and
PyArrow schemas.

`pydantic_to` supports:

- Elasticsearch
    - Pydantic Models to Elasticsearch Mappings and Constants
    - Python Dataclasses to Elasticsearch Mappings and Constants
    - Python TypedDicts to Elasticsearch Mappings and Constants
- OpenSearch (via Elasticsearch with overrides for some field types)
    - Pydantic Models to OpenSearch Mappings and Constants
    - Python Dataclasses to OpenSearch Mappings and Constants
    - Python TypedDicts to OpenSearch Mappings and Constants
- PyArrow (New/Experimental)
    - Pydantic Models to PyArrow Schemas and Constants
    - Python Dataclasses to PyArrow Schemas and Constants
    - Python TypedDicts to PyArrow Schemas and Constants
- TypeScript
    - Pydantic Models to TypeScript Interfaces and Constants
    - Python Dataclasses to TypeScript Interfaces and Constants
    - Python Enums to TypeScript Constants
    - Python TypedDicts to TypeScript Interfaces and Constants

[~150 base types](https://github.com/csabanty/pydantic_to/blob/main/docs/supported_types.md) are tested and supported.

## Table of Contents

- [Why?](#why)
- [Limitations](#limitations)
- [Installation Requirements](#installation-requirements)
- [Optional Dependencies](#optional-dependencies)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [How To](#how-to)
- [More Examples](#more-examples)
- [Development](#development)
- [Contributing](https://github.com/csabanty/pydantic_to/blob/main/CONTRIBUTING.md)
- [License](#license)

## Why?

- Define a single source of truth for your schemas rather than having to consistently sync them.
- Spend less time learning the intricacies of Elasticsearch mapping types.
- Generate deterministic, idempotent schemas with consistent, predictable output.

## Limitations

- Currently only Elasticsearch/OpenSearch, PyArrow, and TypeScript are supported.
    - Relational database schemas, ORMs, and migrations are intentionally avoided.
    - JSON Schema is also avoided because Pydantic already generates it.
    - Protobuf is not covered because stable field numbers make it more than a straightforward export.
- Currently only Pydantic models, dataclasses, and TypedDicts are supported as root models.
    - `attrs` or `mspspec` classes are not currently supported.
- Pydantic Field Limitations
    - Plain Python classes such as `class UserId: ...` emit TypeScript `unknown`, a disabled Elasticsearch object, etc.
    - Some Pydantic features are ignored like: excluded fields, aliases, validation aliases, serialization aliases, field
        validators, and field constraints.
    - See `Accepted but Shallow Today` or `Not Supported` in
        [Excessive Pydantic Demo DTOs](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/dtos/excessive_demo_dtos_pydantic.py)
        for other edge cases.
- Limited customization with strict-ish defaults.
- No builtin CLI. Configs are pure Python.
- Generated code might conflict with linting rules.

## Installation Requirements

- Python >=3.10
- Pydantic 2.12+ (2.14+ on Python 3.14+)

## Optional Dependencies

PyArrow is not installed with pydantic_to. Install it separately to use generated PyArrow schemas.

```bash
pip install pyarrow
```

## Installation

### pip

```bash
pip install pydantic_to
```

### uv

```bash
uv add pydantic_to
```

## Quick Start

This example generates Elasticsearch, PyArrow, and TypeScript schemas and constants for a Company model.

```python
from pathlib import Path
from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner

class Company(BaseModel):
    name: str
    employee_count: int

c = PtFileConfig(file_name="company", models=(Company,),)
output_dir = Path("/Users/me/my_project/schemas/")

r = PtRunner()

# Writes /Users/me/my_project/schemas/elastic_schemas_company.py
r.write_schemas((c,), output_dir, PtOutputType.ELASTIC)

# Writes /Users/me/my_project/schemas/elastic_constants_company.py
r.write_constants((c,), output_dir, PtOutputType.ELASTIC)

# Writes /Users/me/my_project/schemas/pyarrow_schemas_company.py
r.write_schemas((c,), output_dir, PtOutputType.PYARROW)

# Writes /Users/me/my_project/schemas/pyarrow_constants_company.py
r.write_constants((c,), output_dir, PtOutputType.PYARROW)

# Writes /Users/me/my_project/schemas/typescript_schemas_company.ts
r.write_schemas((c,), output_dir, PtOutputType.TYPESCRIPT)

# Writes /Users/me/my_project/schemas/typescript_constants_company.ts
r.write_constants((c,), output_dir, PtOutputType.TYPESCRIPT)
```

## How To

- File Generation
    - [Add custom fields to your schemas that don't exist on the Python models.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/file_generation/add_custom_fields.md)
    - [Change style options like indentation or sorting.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/file_generation/change_style_options.md)
    - [Change the output file names for schema or constants files.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/file_generation/change_output_file_names.md)
    - [Include private or protected fields in your schemas.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/file_generation/include_private_fields.md)
- Constant File Generation
    - [Adjust the names of constant variables.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/constant_file_generation/adjust_constant_names.md)
    - [Change the soft-wrap line length for constants files.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/constant_file_generation/change_line_length.md)
- Output-Specific Options
    - Elasticsearch
        - [Add a custom mapping for a field.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/output_specific_options/add_custom_mapping.md)
        - [Add a dynamic template for a field.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/output_specific_options/add_dynamic_template.md)
        - [Change the default mapping for string fields.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/output_specific_options/change_default_mapping.md)
    - PyArrow
        - [Add a custom Arrow type for a field.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/output_specific_options/add_custom_pyarrow_type.md)
        - [Change default Arrow types.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/output_specific_options/change_default_pyarrow_type.md)
    - TypeScript
        - [Add a custom type for a field.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/output_specific_options/add_custom_type.md)
        - [Change the default type for date fields.](https://github.com/csabanty/pydantic_to/blob/main/docs/how_to_examples/output_specific_options/change_default_type.md)

## More Examples

- Simple demo commands.
    - [Simple Elasticsearch Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_simple_demo_elastic_schemas.py)
    - [Simple PyArrow Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_simple_demo_pyarrow_schemas.py)
    - [Simple TypeScript Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_simple_demo_typescript_schemas.py)
- e2e tests / commands demonstrating all built-in type annotations and a custom annotation subclass.
    - [All Annotations Elasticsearch Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_annotations_demo_elastic_schemas.py)
    - [All Annotations PyArrow Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_annotations_demo_pyarrow_schemas.py)
    - [All Annotations TypeScript Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_annotations_demo_typescript_schemas.py)
- e2e tests / commands demonstrating all PtFileConfig customizations (e.g. custom line length, name overrides, field
    supplements, skip flags, default mappings/types, etc.).
    - [All Customizations Elasticsearch Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_customizations_demo_elastic_schemas.py)
    - [All Customizations PyArrow Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_customizations_demo_pyarrow_schemas.py)
    - [All Customizations TypeScript Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_customizations_demo_typescript_schemas.py)
- e2e tests / commands demonstrating ~150 types.
    - [All Types Elasticsearch Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_types_demo_elastic_schemas.py)
    - [All Types PyArrow Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_types_demo_pyarrow_schemas.py)
    - [All Types TypeScript Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_all_types_demo_typescript_schemas.py)
- e2e tests / commands demonstrating complicated fields types like nested models, unions, self-referential fields, etc.
    - [Excessive Elasticsearch Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_excessive_demo_elastic_schemas.py)
    - [Excessive PyArrow Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_excessive_demo_pyarrow_schemas.py)
    - [Excessive TypeScript Demo](https://github.com/csabanty/pydantic_to/blob/main/src/pydantic_to_demo/cmd/gen_excessive_demo_typescript_schemas.py)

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

### Development: Run Linting, Tests, Doc Generation, Build, Auditing, etc.

```bash
uv run nox
```

### Development: Run Tests

```bash
uv run nox -s tests
```

### Development: Generate API Docs

```bash
uv run nox -s docs
```

### Development: Generate "Supported Types" Docs

```bash
PYTHONPATH=tests uv run python -m pydantic_to_fixtures.generate_supported_types_docs \
    --output docs/supported_types.md \
    --readme README.md
```

### Development: Run Docs Server

```bash
uv run zensical serve
```

## License

MIT
