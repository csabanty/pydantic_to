"""Generate TypeScript constant modules."""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from enum import Enum
from typing import cast

from pydantic import Field
from typing_slop import get_type_value, is_python_type

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.output_generators.base_constants_generator import (
    BaseConstantsGenerator,
)
from pydantic_to.pt_config.pt_config import PtFileConfig
from pydantic_to.pt_config.pt_config_fields import PtFieldSupplementInput
from pydantic_to.utils.naming_utils import (
    camel_to_screaming_snake,
    format_model_full_path,
)


class _TypescriptConstantEntry(_FrozenPydanticModelBase):
    """One constant emitted into a TypeScript constants module.

    Examples:
        _TypescriptConstantEntry(name='COUNT', value_literal="'count'", wrapped=False)
            ->   COUNT: 'count',

        _TypescriptConstantEntry(name='HIGH', value_literal='2', wrapped=False)
            ->   HIGH: 2,

        _TypescriptConstantEntry(name='NESTED__FLAG', value_literal="'nested.flag'", wrapped=False)
            ->   NESTED__FLAG: 'nested.flag',

        _TypescriptConstantEntry(name='LONG_PATH', value_literal=f"'{'a' * 80}'", wrapped=True)
            ->   LONG_PATH:
                   'aaaaaaaa...',
    """

    name: str = Field(
        description="Property key emitted inside the frozen TypeScript object.",
        examples=["COUNT", "ADDRESS__CITY"],
    )
    value_literal: str = Field(
        description="Rendered TypeScript literal emitted for this constant.",
        examples=["'count'", "'address.city'", "'active'", "1"],
    )
    wrapped: bool = Field(
        description="Whether the value wraps onto the next line for line-length limits.",
        examples=[False, True],
    )


class _TypescriptConstantsSection(_FrozenPydanticModelBase):
    """One model's or enum's constants object + union type emitted into a TS constants module."""

    constants: tuple[_TypescriptConstantEntry, ...] = Field(
        description="Constant entries emitted inside the Object.freeze({...}) block.",
    )
    constants_object_name: str = Field(
        description="Exported TypeScript const identifier.",
        examples=["USER_CONSTANTS", "STATUS_ENUM"],
    )
    field_path_type_name: str = Field(
        description="Exported TypeScript union type alias name.",
        examples=["UserFieldPath", "StatusEnum"],
    )
    field_path_type_wrapped: bool = Field(
        description="Whether the export type alias wraps across two lines for line-length limits.",
        examples=[False, True],
    )
    model_full_path: str = Field(
        description="Dotted module and qualified class name of the source model or enum.",
        examples=["my_app.models.User", "my_app.enums.StatusEnum"],
    )


class ConstantsFileGeneratorTypescript(BaseConstantsGenerator):
    """Generate TypeScript constant modules via Jinja templates."""

    def generate_constants_content(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return rendered typescript_constants_*.ts module content for config.

        Args:
            config: File configuration specifying models and constants formatting options.
            traversed_fields: Pre-traversed fields for the models in config.

        Returns:
            Rendered TypeScript constants module source.
        """
        fields_by_root_model = self._group_fields_by_root_model(traversed_fields)
        sections = self._build_constants_sections(config, fields_by_root_model)
        model_paths = tuple(section.model_full_path for section in sections) or (
            config.file_name,
        )

        return self._jinja.render(
            "constants_typescript.ts.j2",
            generated_at=(
                self._jinja.get_generated_at_timestamp()
                if config.style_config.write_generated_timestamps
                else None
            ),
            model_paths=model_paths,
            sections=sections,
        )

    def _build_constants_sections(
        self,
        config: PtFileConfig,
        fields_by_root_model: Mapping[str, Sequence[PtTraversedField]],
    ) -> tuple[_TypescriptConstantsSection, ...]:
        """Build one TypeScript constants section for each model or Enum in config.models."""
        sections: list[_TypescriptConstantsSection] = []

        for model in config.models:
            if is_python_type.is_enum_type(model):
                constant_entries = self._build_enum_constant_entries_for_model(
                    config, cast("type[Enum]", model)
                )
                constants_object_name = camel_to_screaming_snake(model.__name__)
                field_path_type_name = model.__name__
            else:
                model_fields = fields_by_root_model.get(model.__name__, ())
                constant_entries = self._build_model_field_constant_entries(
                    config, model_fields
                )
                constants_object_name = (
                    f"{camel_to_screaming_snake(model.__name__)}_CONSTANTS"
                )
                field_path_type_name = f"{model.__name__}FieldPath"

            single_line_type = (
                f"export type {field_path_type_name} = "
                f"typeof {constants_object_name}[keyof typeof {constants_object_name}];"
            )
            sections.append(
                _TypescriptConstantsSection(
                    constants=constant_entries,
                    constants_object_name=constants_object_name,
                    field_path_type_name=field_path_type_name,
                    field_path_type_wrapped=len(single_line_type)
                    > config.constants_config.line_length,
                    model_full_path=format_model_full_path(model),
                )
            )

        return tuple(sections)

    def _build_enum_constant_entries_for_model(
        self,
        config: PtFileConfig,
        model: type[Enum],
    ) -> tuple[_TypescriptConstantEntry, ...]:
        """Emit Enum member name -> TypeScript literal constants in definition order.

        Examples:
            model=StatusEnum(ACTIVE='active', CLOSED='closed')
                -> (
                    _TypescriptConstantEntry(name='ACTIVE', value_literal="'active'", wrapped=False),
                    _TypescriptConstantEntry(name='CLOSED', value_literal="'closed'", wrapped=False),
                )

            model=PriorityEnum(HIGH=2, LOW=1)
                -> (
                    _TypescriptConstantEntry(name='HIGH', value_literal='2', wrapped=False),
                    _TypescriptConstantEntry(name='LOW', value_literal='1', wrapped=False),
                )

            model=StatusEnum(ACTIVE='active', _INTERNAL='internal', CLOSED='closed'),
            skip_protected_vars=True
                -> (
                    _TypescriptConstantEntry(name='ACTIVE', value_literal="'active'", wrapped=False),
                    _TypescriptConstantEntry(name='CLOSED', value_literal="'closed'", wrapped=False),
                )
        """
        constant_entries: list[_TypescriptConstantEntry] = []

        for member in model:
            # Model fields are filtered during traversal. Enum members bypass traversal,
            # so apply the same field configuration here like should_skip_field.
            # Python outputs skip enums entirely to avoid duplication.
            if config.fields_config.should_skip_field(member.name, model):
                continue

            value_literal = self._enum_member_ts_literal(member)
            single_line = f"  {member.name}: {value_literal},"
            constant_entries.append(
                _TypescriptConstantEntry(
                    name=member.name,
                    value_literal=value_literal,
                    wrapped=len(single_line) > config.constants_config.line_length,
                )
            )

        return tuple(constant_entries)

    def _build_model_field_constant_entries(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> tuple[_TypescriptConstantEntry, ...]:
        """Build TypeScript constants in the configured order from traversed leaf field paths.

        Nested structured container fields (Pydantic models, dataclasses, and TypedDicts) are skipped (only their leaf children
        become constants). field_supplement_func siblings are included when set.

        Examples:
            traversed_fields ≈ (
                PtTraversedField(field_name='count', field_path='count', pt_type=PtType.INT, ...),
                PtTraversedField(field_name='nested', field_path='nested', pt_type=PtType.PYDANTIC_MODEL, ...),
                PtTraversedField(
                    field_name='flag',
                    field_path='nested.flag',
                    pt_type=PtType.BOOL,
                    ...,
                ),
            )
                -> (
                    _TypescriptConstantEntry(name='COUNT', value='count', wrapped=False),
                    _TypescriptConstantEntry(
                        name='NESTED__FLAG',
                        value='nested.flag',
                        wrapped=False,
                    ),
                )

            traversed_fields ≈ (
                PtTraversedField(field_name='value', field_path='value', pt_type=PtType.STR, ...),
            )
            + field_supplement_func(PtFieldSupplementInput(field_name='value', type_hint=float)) -> {'value_percentile': {'type': 'float'}}
                -> (
                    _TypescriptConstantEntry(name='VALUE', value='value', wrapped=False),
                    _TypescriptConstantEntry(
                        name='VALUE_PERCENTILE',
                        value='value_percentile',
                        wrapped=False,
                    ),
                )
        """
        field_paths = self._collect_field_paths(config, traversed_fields)
        return self._collect_constant_entries(config, field_paths)

    def _collect_constant_entries(
        self,
        config: PtFileConfig,
        field_paths: Collection[str],
    ) -> tuple[_TypescriptConstantEntry, ...]:
        """Turn field_paths into ordered name/value_literal/wrapped constant entries.

        Examples:
            field_paths={'nested.flag', 'count'}
                -> (
                    _TypescriptConstantEntry(name='COUNT', value_literal="'count'", wrapped=False),
                    _TypescriptConstantEntry(
                        name='NESTED__FLAG',
                        value_literal="'nested.flag'",
                        wrapped=False,
                    ),
                )

            field_paths={'value', 'value_percentile'}
                -> (
                    _TypescriptConstantEntry(name='VALUE', value_literal="'value'", wrapped=False),
                    _TypescriptConstantEntry(
                        name='VALUE_PERCENTILE',
                        value_literal="'value_percentile'",
                        wrapped=False,
                    ),
                )
        """
        constant_entries: list[_TypescriptConstantEntry] = []

        for field_path in (
            sorted(field_paths) if config.style_config.sort_keys else field_paths
        ):
            constant_name = config.constants_config.name_transform_func(field_path)
            value_literal = f"'{field_path}'"
            single_line = f"  {constant_name}: {value_literal},"
            wrapped = len(single_line) > config.constants_config.line_length
            constant_entries.append(
                _TypescriptConstantEntry(
                    name=constant_name,
                    value_literal=value_literal,
                    wrapped=wrapped,
                )
            )

        return tuple(constant_entries)

    def _collect_field_paths(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> tuple[str, ...]:
        """Collect ordered, deduplicated leaf field paths (plus supplements) from traversed_fields.

        Examples:
            traversed_fields ≈ (
                PtTraversedField(field_name='count', field_path='count', pt_type=PtType.INT, ...),
                PtTraversedField(field_name='nested', field_path='nested', pt_type=PtType.PYDANTIC_MODEL, ...),
                PtTraversedField(
                    field_name='flag',
                    field_path='nested.flag',
                    pt_type=PtType.BOOL,
                    ...,
                ),
                PtTraversedField(field_name='tags', field_path='tags', pt_type=PtType.LIST, ...),
            )
                -> ('count', 'nested.flag', 'tags')
        """
        field_paths: dict[str, None] = {}
        all_field_paths = tuple(field.field_path for field in traversed_fields)

        for field in traversed_fields:
            # Skip MODEL containers that have nested children (e.g. nested with nested.flag).
            # Empty nested classes still emit their own path so clients can reference the object.
            if field.pt_type.is_expandable_object():
                child_prefix = f"{field.field_path}."
                if any(path.startswith(child_prefix) for path in all_field_paths):
                    continue

            field_paths[field.field_path] = None
            field_paths.update(
                dict.fromkeys(self._collect_supplemented_field_paths(config, field))
            )

        return tuple(field_paths)

    def _collect_supplemented_field_paths(
        self,
        config: PtFileConfig,
        field: PtTraversedField,
    ) -> tuple[str, ...]:
        """Return sibling paths from field_supplement_func for field, when configured.

        field_supplement_func returns extra field names (dict keys) to emit next to the
        traversed field. Paths keep the parent prefix of field.field_path.

        Examples:
            field ≈ PtTraversedField(field_name='value', field_path='value', ...)
            field_supplement_func(PtFieldSupplementInput(field_name='value', type_hint=float)) -> {'value_percentile': {'type': 'float'}}
                -> ('value_percentile',)

            field ≈ PtTraversedField(field_name='value', field_path='nested.value', ...)
            field_supplement_func(PtFieldSupplementInput(field_name='value', type_hint=float)) -> {'value_percentile': {'type': 'float'}}
                -> ('nested.value_percentile',)

            field_supplement_func is None, or returns None
                -> ()
        """
        if config.fields_config.field_supplement_func is None:
            return ()

        supplemented_fields = config.fields_config.field_supplement_func(
            PtFieldSupplementInput(
                field_name=field.field_name, type_hint=field.type_hint
            )
        )
        if supplemented_fields is None:
            return ()

        path_prefix = field.field_path[: -len(field.field_name)]
        return tuple(
            f"{path_prefix}{supplemented_name}"
            for supplemented_name in supplemented_fields
        )

    def _enum_member_ts_literal(self, member: Enum) -> str:
        """Return the TypeScript literal written for an Enum member constant value.

        str Enum values are single-quoted, bool/int/float values become TypeScript
        boolean/number literals, and objects with display_name (e.g. a SchemaSpec
        value object) use that string.

        Examples:
            StatusEnum.ACTIVE where value='active' -> "'active'"
            PriorityEnum.HIGH where value=2 -> '2'
            RoleEnum.ADMIN where value.display_name='Administrator' -> "'Administrator'"
        """
        try:
            value = get_type_value.get_enum_member_scalar_value(member)
        except TypeError as exc:
            raise TypeError(
                f"Enum member {member!r} value {member.value!r} is not a str, bool, int, "
                "or float and has no display_name string; cannot emit TypeScript constants."
            ) from exc

        if isinstance(value, str):
            return f"'{value}'"

        if isinstance(value, bool):
            return "true" if value else "false"

        return str(value)

    def _group_fields_by_root_model(
        self,
        traversed_fields: Sequence[PtTraversedField],
    ) -> dict[str, list[PtTraversedField]]:
        """Group traversed fields by their top-level root_model_name."""
        fields_by_root_model: dict[str, list[PtTraversedField]] = {}

        for field in traversed_fields:
            fields_by_root_model.setdefault(field.root_model_name, []).append(field)

        return fields_by_root_model
