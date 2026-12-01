"""Generate TypeScript schema modules."""

from __future__ import annotations

from collections.abc import Sequence
from functools import cached_property
from typing import Final

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.dtos.pt_config import PydanticToFileConfig
from pydantic_to.output_generators.base_schemas_generator import BaseSchemasGenerator
from pydantic_to.type_converters.type_converter_typescript import (
    TypeConverterTypescript,
)

_SCHEMAS_TYPESCRIPT_TEMPLATE: Final[str] = "schemas_typescript.ts.j2"


class _PtTypescriptSchemaField(_FrozenPydanticModelBase):
    """One field inside a generated TypeScript schema."""

    name: str
    optional: bool
    ts_type: str


class _PtTypescriptSchema(_FrozenPydanticModelBase):
    """One generated TypeScript schema type."""

    fields: tuple[_PtTypescriptSchemaField, ...]
    name: str


class SchemasFileGeneratorTypescript(BaseSchemasGenerator):
    """Generate TypeScript schema modules via Jinja templates."""

    _type_converter = cached_property(lambda self: TypeConverterTypescript())

    def generate_schemas_content(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return typescript_schemas_*.ts module content for config."""
        schemas = self._build_schemas(config, traversed_fields)
        return self._render_schemas_file(schemas)

    def _build_schemas(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> tuple[_PtTypescriptSchema, ...]:
        """Group traversed fields into TypeScript schema DTOs by model_name.

        Model emission order follows first appearance in traversed_fields (which
        follows config.models order, then nested discovery). Field names within each
        model stay sorted for stable diffs.

        Examples:
            fields for NestedModel.flag + ExampleModel.count
                -> (_PtTypescriptSchema(name='ExampleModel', ...),
                    _PtTypescriptSchema(name='NestedModel', ...))
        """
        # Dict-of-dicts so nested models reached via multiple parents (e.g. UserAddress)
        # only emit each field once. Insertion order preserves config.models order.
        fields_by_model: dict[str, dict[str, _PtTypescriptSchemaField]] = {}

        for field in traversed_fields:
            model_fields = fields_by_model.setdefault(field.model_name, {})
            if field.field_name in model_fields:
                continue

            model_fields[field.field_name] = _PtTypescriptSchemaField(
                name=field.field_name,
                optional=field.optional,
                ts_type=self._type_converter.convert_type_hint(field.type_hint, config),
            )

        return tuple(
            _PtTypescriptSchema(
                name=model_name,
                fields=tuple(
                    fields_by_model[model_name][field_name]
                    for field_name in sorted(fields_by_model[model_name])
                ),
            )
            for model_name in fields_by_model
        )

    def _render_schemas_file(self, schemas: Sequence[_PtTypescriptSchema]) -> str:
        """Render a TypeScript module containing the given schemas.

        Examples:
            schemas=[_PtTypescriptSchema(name='User', fields=(...))]
                -> export interface User { ... }
        """
        return self._jinja.render(
            _SCHEMAS_TYPESCRIPT_TEMPLATE,
            schemas=schemas,
        )
