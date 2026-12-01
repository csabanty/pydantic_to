"""Generate TypeScript constant modules."""

from __future__ import annotations

from collections.abc import Collection, Sequence
from enum import Enum

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.dtos.pt_config import PydanticToFileConfig
from pydantic_to.output_generators.base_constants_generator import (
    BaseConstantsGenerator,
)


class _TypescriptConstantEntry(_FrozenPydanticModelBase):
    """One constant emitted into a TypeScript constants module.

    Examples:
        _TypescriptConstantEntry(name='COUNT', value='count', wrapped=False)
            ->   COUNT: 'count',

        _TypescriptConstantEntry(name='NESTED__FLAG', value='nested.flag', wrapped=False)
            ->   NESTED__FLAG: 'nested.flag',

        _TypescriptConstantEntry(name='LONG_PATH', value='a' * 80, wrapped=True)
            ->   LONG_PATH:
                   'aaaaaaaa...',
    """

    name: str
    value: str
    wrapped: bool


class ConstantsFileGeneratorTypescript(BaseConstantsGenerator):
    """Generate TypeScript constant modules via Jinja templates."""

    def generate_constants_content(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return typescript_constants_*.ts module content for config."""
        constant_entries = self._build_constant_entries(config, traversed_fields)
        return self._render_constants_file(
            config.file_name,
            constant_entries,
            config.constants_config.line_length,
            enum_constants=self._config_is_enum_only(config),
        )

    def _build_constant_entries(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> tuple[_TypescriptConstantEntry, ...]:
        """Build constants from BaseModel field paths and/or Enum members.

        Enum member constants are emitted first (definition order per Enum), then
        flattened BaseModel field-path constants (sorted). Mixed configs are allowed.

        Examples:
            models=(StatusEnum,), StatusEnum(ACTIVE='active', CLOSED='closed')
                -> (
                    _TypescriptConstantEntry(name='ACTIVE', value='active', wrapped=False),
                    _TypescriptConstantEntry(name='CLOSED', value='closed', wrapped=False),
                )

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
        """
        return self._build_enum_constant_entries(
            config
        ) + self._build_model_field_constant_entries(config, traversed_fields)

    def _build_enum_constant_entries(
        self,
        config: PydanticToFileConfig,
    ) -> tuple[_TypescriptConstantEntry, ...]:
        """Emit Enum member name -> string value constants in definition order.

        Examples:
            models=(StatusEnum,), StatusEnum(ACTIVE='active', CLOSED='closed')
                -> (
                    _TypescriptConstantEntry(name='ACTIVE', value='active', wrapped=False),
                    _TypescriptConstantEntry(name='CLOSED', value='closed', wrapped=False),
                )

            models=(StatusEnum,),
            StatusEnum(ACTIVE='active', _INTERNAL='internal', CLOSED='closed'),
            skip_protected_vars=True
                -> (
                    _TypescriptConstantEntry(name='ACTIVE', value='active', wrapped=False),
                    _TypescriptConstantEntry(name='CLOSED', value='closed', wrapped=False),
                )
        """
        constant_entries: list[_TypescriptConstantEntry] = []

        for model in config.models:
            if not (isinstance(model, type) and issubclass(model, Enum)):
                continue

            for member in model:
                if config.fields_config.should_skip_field(member.name, model):
                    continue

                value = self._enum_member_string_value(member)
                single_line = f"  {member.name}: '{value}',"
                constant_entries.append(
                    _TypescriptConstantEntry(
                        name=member.name,
                        value=value,
                        wrapped=len(single_line) > config.constants_config.line_length,
                    )
                )

        return tuple(constant_entries)

    def _build_model_field_constant_entries(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> tuple[_TypescriptConstantEntry, ...]:
        """Build sorted TypeScript constants from traversed leaf field paths.

        Nested PtType.PYDANTIC_MODEL container fields are skipped (only their leaf children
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
            + field_supplement_func('value', ...) -> {'value_percentile': {'type': 'float'}}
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
        config: PydanticToFileConfig,
        field_paths: Collection[str],
    ) -> tuple[_TypescriptConstantEntry, ...]:
        """Turn field_paths into sorted name/value/wrapped constant entries.

        Examples:
            field_paths={'nested.flag', 'count'}
                -> (
                    _TypescriptConstantEntry(name='COUNT', value='count', wrapped=False),
                    _TypescriptConstantEntry(
                        name='NESTED__FLAG',
                        value='nested.flag',
                        wrapped=False,
                    ),
                )

            field_paths={'value', 'value_percentile'}
                -> (
                    _TypescriptConstantEntry(name='VALUE', value='value', wrapped=False),
                    _TypescriptConstantEntry(
                        name='VALUE_PERCENTILE',
                        value='value_percentile',
                        wrapped=False,
                    ),
                )
        """
        constant_entries: list[_TypescriptConstantEntry] = []

        for field_path in sorted(field_paths):
            constant_name = config.constants_config.name_transform_func(field_path)
            single_line = f"  {constant_name}: '{field_path}',"
            wrapped = len(single_line) > config.constants_config.line_length
            constant_entries.append(
                _TypescriptConstantEntry(
                    name=constant_name,
                    value=field_path,
                    wrapped=wrapped,
                )
            )

        return tuple(constant_entries)

    def _collect_field_paths(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> frozenset[str]:
        """Collect leaf field paths (plus supplements) from traversed_fields.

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
                -> frozenset({'count', 'nested.flag', 'tags'})
        """
        field_paths: set[str] = set()
        all_field_paths = tuple(field.field_path for field in traversed_fields)

        for field in traversed_fields:
            # Skip MODEL containers that have nested children (e.g. nested with nested.flag).
            # Empty nested models still emit their own path so clients can reference the object.
            if field.pt_type.is_expandable_object():
                child_prefix = f"{field.field_path}."
                if any(path.startswith(child_prefix) for path in all_field_paths):
                    continue

            field_paths.add(field.field_path)
            field_paths.update(self._collect_supplemented_field_paths(config, field))

        return frozenset(field_paths)

    def _collect_supplemented_field_paths(
        self,
        config: PydanticToFileConfig,
        field: PtTraversedField,
    ) -> tuple[str, ...]:
        """Return sibling paths from field_supplement_func for field, when configured.

        field_supplement_func returns extra field names (dict keys) to emit next to the
        traversed field. Paths keep the parent prefix of field.field_path.

        Examples:
            field ≈ PtTraversedField(field_name='value', field_path='value', ...)
            field_supplement_func('value', ...) -> {'value_percentile': {'type': 'float'}}
                -> ('value_percentile',)

            field ≈ PtTraversedField(field_name='value', field_path='nested.value', ...)
            field_supplement_func('value', ...) -> {'value_percentile': {'type': 'float'}}
                -> ('nested.value_percentile',)

            field_supplement_func is None, or returns None
                -> ()
        """
        if config.fields_config.field_supplement_func is None:
            return ()

        supplemented_fields = config.fields_config.field_supplement_func(
            field.field_name, field.type_hint
        )
        if supplemented_fields is None:
            return ()

        path_prefix = field.field_path[: -len(field.field_name)]
        return tuple(
            f"{path_prefix}{supplemented_name}"
            for supplemented_name in supplemented_fields
        )

    def _config_is_enum_only(self, config: PydanticToFileConfig) -> bool:
        """Return True when every models entry is an Enum class.

        Examples:
            models=(StatusEnum,) -> True
            models=(ExampleModel,) -> False
            models=(StatusEnum, ExampleModel) -> False
        """
        return all(
            isinstance(model, type) and issubclass(model, Enum)
            for model in config.models
        )

    def _enum_member_string_value(self, member: Enum) -> str:
        """Return the string written for an Enum member constant value.

        str Enum values are used directly. Objects with display_name (e.g. a SchemaSpec
        value object) use that attribute.

        Examples:
            StatusEnum.ACTIVE where value='active' -> 'active'
            RoleEnum.ADMIN where value.display_name='Administrator' -> 'Administrator'
        """
        value = member.value
        if isinstance(value, str):
            return value

        display_name = getattr(value, "display_name", None)
        if isinstance(display_name, str):
            return display_name

        raise TypeError(
            f"Enum member {member!r} value {value!r} is not a str and has no "
            "display_name string; cannot emit TypeScript constants."
        )

    def _render_constants_file(
        self,
        file_name: str,
        constant_entries: Sequence[_TypescriptConstantEntry],
        constants_line_length: int,
        *,
        enum_constants: bool,
    ) -> str:
        """Render a typescript_constants_*.ts module for file_name.

        Examples:
            file_name='example_status', enum_constants=True
                -> export const EXAMPLE_STATUS = { ... }
                   export type ExampleStatus = typeof EXAMPLE_STATUS[keyof ...]

            file_name='user', enum_constants=False
                -> export const USER_CONSTANTS = { ... }
                   export type UserFieldPath = typeof USER_CONSTANTS[...]
        """
        if enum_constants:
            constants_object_name = file_name.upper()
            field_path_type_name = "".join(
                part[:1].upper() + part[1:] for part in file_name.split("_") if part
            )
        else:
            constants_object_name = f"{file_name.upper()}_CONSTANTS"
            field_path_type_name = f"{file_name.title().replace('_', '')}FieldPath"

        single_line_type = (
            f"export type {field_path_type_name} = "
            f"typeof {constants_object_name}[keyof typeof {constants_object_name}];"
        )

        return self._jinja.render(
            "constants_typescript.ts.j2",
            constants_object_name=constants_object_name,
            constants=constant_entries,
            field_path_type_name=field_path_type_name,
            field_path_type_wrapped=len(single_line_type) > constants_line_length,
        )
