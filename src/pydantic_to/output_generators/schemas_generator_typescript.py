"""Generate TypeScript schema modules."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from functools import cached_property
from typing import Final

from pydantic import Field
from typing_slop import get_python_type, is_python_type

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.output_generators.base_schemas_generator import BaseSchemasGenerator
from pydantic_to.pt_config.pt_config import PtFileConfig
from pydantic_to.type_converters.type_converter_typescript import (
    TypeConverterTypescript,
)
from pydantic_to.utils.naming_utils import format_model_full_path

_LOG = logging.getLogger(__name__)
_SCHEMAS_TYPESCRIPT_TEMPLATE: Final[str] = "schemas_typescript.ts.j2"


class _PtTypescriptSchemaField(_FrozenPydanticModelBase):
    """One field inside a generated TypeScript schema."""

    name: str = Field(
        description="Property name emitted on the TypeScript interface.",
        examples=["email", "id"],
    )
    optional: bool = Field(
        description="Whether the property gets a trailing question mark (?).",
        examples=[True, False],
    )
    ts_type: str = Field(
        description="Rendered TypeScript type expression.",
        examples=["string", "string | null"],
    )


class _PtTypescriptSchema(_FrozenPydanticModelBase):
    """One generated TypeScript schema type."""

    fields: tuple[_PtTypescriptSchemaField, ...] = Field(
        description="Ordered fields emitted inside the TypeScript interface body.",
    )
    model_full_path: str = Field(
        description="Dotted module and qualified class name of the source model.",
        examples=["my_app.models.User", "my_app.models.Address"],
    )
    name: str = Field(
        description="Interface name emitted in TypeScript.",
        examples=["User", "Address"],
    )


class SchemasFileGeneratorTypescript(BaseSchemasGenerator):
    """Generate TypeScript schema modules via Jinja templates."""

    _type_converter = cached_property(lambda self: TypeConverterTypescript())

    def generate_schemas_content(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return rendered typescript_schemas_*.ts module content for config.

        Args:
            config: File configuration specifying models and schema options.
            traversed_fields: Pre-traversed fields for the models in config.

        Returns:
            Rendered TypeScript schemas module source.
        """
        schemas = self._build_schemas(config, traversed_fields)
        model_paths_list: list[str] = []
        for model in config.models:
            if is_python_type.is_enum_type(model):
                _LOG.warning(
                    "Skipping top-level Enum %s for TypeScript schema generation (file_name=%s): "
                    "top-level enums are only supported for constant generation.",
                    format_model_full_path(model),
                    config.file_name,
                )
                continue

            model_paths_list.append(format_model_full_path(model))

        model_paths = tuple(model_paths_list) or (config.file_name,)
        return self._render_schemas_file(config, schemas, model_paths)

    def _build_schemas(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> tuple[_PtTypescriptSchema, ...]:
        """Group traversed fields into TypeScript schema DTOs by model_name.

        Pydantic model, dataclass, and TypedDict emission order follows first appearance in traversed_fields (which
        follows config.models order, then nested discovery). Field names within each
        class follow style_config.sort_keys.

        Examples:
            fields for NestedModel.flag + ExampleModel.count
                -> (_PtTypescriptSchema(name='ExampleModel', ...),
                    _PtTypescriptSchema(name='NestedModel', ...))
        """
        # Dict-of-dicts so nested classes reached via multiple parents (e.g. UserAddress)
        # only emit each field once. Insertion order preserves config.models order.
        fields_by_model: dict[str, dict[str, _PtTypescriptSchemaField]] = {}
        model_full_paths: dict[str, str] = {
            model.__name__: format_model_full_path(model) for model in config.models
        }

        for field in traversed_fields:
            model_fields = fields_by_model.setdefault(field.model_name, {})
            if field.field_name in model_fields:
                continue

            model_fields[field.field_name] = _PtTypescriptSchemaField(
                name=field.field_name,
                optional=field.optional,
                ts_type=self._type_converter.convert_type_hint(field.type_hint, config),
            )
            for nested_model in get_python_type.get_collection_model_types(
                field.type_hint
            ):
                # Emit an interface even for an empty class, e.g. list[EmptyModel].
                fields_by_model.setdefault(nested_model.__name__, {})
                model_full_paths.setdefault(
                    nested_model.__name__,
                    format_model_full_path(nested_model),
                )

        return tuple(
            _PtTypescriptSchema(
                fields=tuple(
                    fields_by_model[model_name][field_name]
                    for field_name in (
                        sorted(fields_by_model[model_name])
                        if config.style_config.sort_keys
                        else fields_by_model[model_name]
                    )
                ),
                model_full_path=model_full_paths.get(model_name, model_name),
                name=model_name,
            )
            for model_name in fields_by_model
        )

    def _render_schemas_file(
        self,
        config: PtFileConfig,
        schemas: Sequence[_PtTypescriptSchema],
        model_paths: Sequence[str],
    ) -> str:
        """Render a TypeScript module containing the given schemas.

        Examples:
            schemas=[_PtTypescriptSchema(name='User', fields=(...))]
                -> export interface User { ... }
        """
        return self._jinja.render(
            _SCHEMAS_TYPESCRIPT_TEMPLATE,
            generated_at=(
                self._jinja.get_generated_at_timestamp()
                if config.style_config.write_generated_timestamps
                else None
            ),
            model_paths=model_paths,
            schemas=schemas,
        )
