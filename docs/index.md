<!-- markdownlint-disable-file MD041 -->

<!-- disable MD041 (just use the logo as a psuedo-h1) -->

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

[~150 base types](supported_types.md) are tested and supported.

## Table of Contents

- [API Reference](api.md)
- [Contributing](contributing.md)
- [Development](development.md)
- [Examples](examples.md)
- [Installation](installation.md)
- [Supported Types](supported_types.md)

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
