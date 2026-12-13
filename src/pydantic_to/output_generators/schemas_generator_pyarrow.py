"""Generate PyArrow schema modules."""

from __future__ import annotations

import ast
from collections.abc import Collection, Mapping, Sequence
from functools import cached_property

from pydantic import Field
from typing_slop import get_python_type, is_python_type, is_type_hint

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.output_generators.base_schemas_generator import BaseSchemasGenerator
from pydantic_to.pt_config.pt_config import PtFileConfig
from pydantic_to.pt_config.pt_config_fields import PtFieldSupplementInput
from pydantic_to.type_converters.type_converter_pyarrow import TypeConverterPyArrow
from pydantic_to.utils.naming_utils import (
    camel_to_screaming_snake,
    format_model_full_path,
    format_python_model_name,
)
from pydantic_to.utils.python_expression_utils import format_python_expression


class _PyArrowSchemaSection(_FrozenPydanticModelBase):
    """One model's rendered PyArrow schema."""

    model_full_path: str = Field(
        description="Dotted module and qualified class name of the source model.",
        examples=["my_app.models.User", "my_app.models.UserProfile"],
    )
    schemas_body: str = Field(
        description="Formatted Python expression constructing a PyArrow schema.",
        examples=["pa.schema((pa.field('id', pa.int64(), nullable=False),))"],
    )
    schemas_const: str = Field(
        description="Module-level PyArrow schema constant name.",
        examples=["USER_PYARROW_SCHEMAS"],
    )


class SchemasFileGeneratorPyArrow(BaseSchemasGenerator):
    """Generate executable PyArrow schema Python modules via Jinja templates."""

    _type_converter = cached_property(lambda self: TypeConverterPyArrow())

    def generate_schemas_content(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return rendered pyarrow_schemas_*.py module content for config.

        Args:
            config: File configuration specifying models and PyArrow options.
            traversed_fields: Pre-traversed fields for the models in config.

        Returns:
            Rendered Python PyArrow schemas module source.
        """
        fields_by_model = self._group_fields_by_model(traversed_fields)
        schema_sections = self._build_schema_sections(
            config, traversed_fields, fields_by_model
        )
        model_paths = tuple(section.model_full_path for section in schema_sections) or (
            config.file_name,
        )

        return self._jinja.render(
            "schemas_pyarrow.py.j2",
            generated_at=(
                self._jinja.get_generated_at_timestamp()
                if config.style_config.write_generated_timestamps
                else None
            ),
            model_paths=model_paths,
            schemas=schema_sections,
            uses_typing_cast=any(
                "cast(" in section.schemas_body for section in schema_sections
            ),
        )

    def _assign_supplemented_field_expressions(
        self,
        expressions: dict[str, str],
        config: PtFileConfig,
        field: PtTraversedField,
    ) -> None:
        """Write field_supplement_func sibling expressions next to field.

        Mutates expressions in place with any supplemented sibling fields.
        """
        if config.fields_config.field_supplement_func is None:
            return

        supplemented_fields = config.fields_config.field_supplement_func(
            PtFieldSupplementInput(
                field_name=field.field_name, type_hint=field.type_hint
            )
        )
        if supplemented_fields is None:
            return

        for name, supplemental_type in supplemented_fields.items():
            if not isinstance(supplemental_type, str):
                raise TypeError(
                    "PyArrow field supplements must be Python type expressions"
                )

            expressions[name] = f"pa.field({name!r}, {supplemental_type})"

    def _build_field_expressions(
        self,
        config: PtFileConfig,
        fields: Collection[PtTraversedField],
    ) -> dict[str, str]:
        """Convert model fields and their configured sibling supplements.

        Examples:
            A required count:int becomes pa.field('count', pa.int64(), nullable=False).
            A supplement can add count_string beside count.
        """
        expressions: dict[str, str] = {}

        for field in fields:
            expressions[field.field_name] = self._convert_traversed_field_expression(
                field, config
            )
            self._assign_supplemented_field_expressions(expressions, config, field)

        return expressions

    def _build_model_fields(
        self,
        model: type[object],
        config: PtFileConfig,
        fields_by_model: Mapping[str, Mapping[str, PtTraversedField]],
    ) -> tuple[str, ...]:
        """Build one model's filtered fields in the configured order."""
        fields = fields_by_model.get(model.__name__, {}).values()
        ordered_fields = (
            sorted(fields, key=lambda field: field.field_name)
            if config.style_config.sort_keys
            else fields
        )
        expressions = self._build_field_expressions(config, ordered_fields)
        names = sorted(expressions) if config.style_config.sort_keys else expressions

        return tuple(expressions[name] for name in names)

    def _build_schema_section(
        self,
        model: type[object],
        field_expressions: Sequence[str],
    ) -> _PyArrowSchemaSection:
        """Build one rendered schema section for model.

        Examples:
            User with an id field becomes USER_PYARROW_SCHEMAS = pa.schema((pa.field(...),)).
            A model with no included fields becomes pa.schema(()).
        """
        schemas_const = f"{camel_to_screaming_snake(format_python_model_name(model))}_PYARROW_SCHEMAS"
        assignment_prefix = f"{schemas_const}: pa.Schema = "

        # A trailing comma keeps a single field inside a tuple, rather than parentheses.
        fields_body = ", ".join(field_expressions)
        if field_expressions:
            fields_body += ","

        schemas_expression = format_python_expression(
            f"pa.schema(({fields_body}))", prefix=assignment_prefix
        )

        return _PyArrowSchemaSection(
            model_full_path=format_model_full_path(model),
            schemas_const=schemas_const,
            schemas_body=schemas_expression[len(assignment_prefix) :],
        )

    def _build_schema_sections(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
        fields_by_model: Mapping[str, Mapping[str, PtTraversedField]],
    ) -> tuple[_PyArrowSchemaSection, ...]:
        """Emit referenced nested schemas before the models that use them.

        An enum describes values rather than named fields, so it has no standalone
        pa.Schema. Enum-typed fields are generated normally.
        """
        models_by_constant = {
            f"{camel_to_screaming_snake(format_python_model_name(model))}_PYARROW_SCHEMAS": model
            for model in config.models
            if not is_python_type.is_enum_type(model)
        }
        for field in traversed_fields:
            for model in get_python_type.get_collection_model_types(field.type_hint):
                models_by_constant[
                    f"{camel_to_screaming_snake(format_python_model_name(model))}_PYARROW_SCHEMAS"
                ] = model

        sections: dict[str, _PyArrowSchemaSection] = {}
        for model in config.models:
            if not is_python_type.is_enum_type(model):
                self._append_schema_section(
                    model,
                    config,
                    fields_by_model,
                    models_by_constant,
                    sections,
                    frozenset(),
                )

        return tuple(sections.values())

    def _append_schema_section(
        self,
        model: type[object],
        config: PtFileConfig,
        fields_by_model: Mapping[str, Mapping[str, PtTraversedField]],
        models_by_constant: Mapping[str, type[object]],
        sections: dict[str, _PyArrowSchemaSection],
        active_models: frozenset[str],
    ) -> None:
        """Append a model after its dependencies, rejecting recursive schema references.

        Each branch receives its own active model set. Sibling fields may reference
        the same schema, while a cycle such as Node.parent: Node fails clearly.
        """
        model_name = model.__name__
        if model_name in sections:
            return

        if model_name in active_models:
            raise ValueError(f"Recursive PyArrow model is unsupported: {model_name}")

        fields = self._build_model_fields(model, config, fields_by_model)
        next_active_models = active_models.union({model_name})
        for expression in fields:
            for node in ast.walk(ast.parse(expression, mode="eval")):
                if isinstance(node, ast.Name) and node.id in models_by_constant:
                    self._append_schema_section(
                        models_by_constant[node.id],
                        config,
                        fields_by_model,
                        models_by_constant,
                        sections,
                        next_active_models,
                    )

        sections[model_name] = self._build_schema_section(model, fields)

    def _convert_traversed_field_expression(
        self,
        field: PtTraversedField,
        config: PtFileConfig,
    ) -> str:
        """Convert a field's type and nullability, adding field context to errors.

        Examples:
            count:int becomes pa.field('count', pa.int64(), nullable=False).
            count:int | None uses nullable=True with the same storage type.
        """
        try:
            type_expression = self._type_converter.convert_type_hint(
                field.type_hint, config
            )
        except (ValueError, TypeError) as exc:
            raise type(exc)(
                f"field_name={field.field_name!r} type_hint={field.type_hint!r}: {exc}"
            ) from exc

        nullable = (
            field.optional
            or is_type_hint.is_nullable_type_hint(field.type_hint)
            or type_expression == "pa.null()"
        )

        return (
            f"pa.field({field.field_name!r}, {type_expression}, nullable={nullable!r})"
        )

    def _group_fields_by_model(
        self,
        traversed_fields: Sequence[PtTraversedField],
    ) -> dict[str, dict[str, PtTraversedField]]:
        """Group traversed fields by their owning model and field name.

        A nested model may be visited through several root fields. Keep one copy of each
        field so every occurrence produces the same struct definition.
        """
        fields_by_model: dict[str, dict[str, PtTraversedField]] = {}

        for field in traversed_fields:
            fields_by_model.setdefault(field.model_name, {})[field.field_name] = field

        return fields_by_model
