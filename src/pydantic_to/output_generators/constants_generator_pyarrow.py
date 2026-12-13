"""Generate PyArrow constant modules."""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence

from pydantic import Field
from typing_slop import is_python_type

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from pydantic_to.dtos.internal_dtos import PtTraversedField, PtType
from pydantic_to.output_generators.base_constants_generator import (
    BaseConstantsGenerator,
)
from pydantic_to.pt_config.pt_config import PtFileConfig
from pydantic_to.pt_config.pt_config_fields import PtFieldSupplementInput
from pydantic_to.utils.naming_utils import (
    format_model_full_path,
    format_python_model_name,
)


class _PyArrowConstantEntry(_FrozenPydanticModelBase):
    """One constant emitted into a PyArrow constants module.

    Examples:
        _PyArrowConstantEntry(name='ID', value='id', wrapped=False)
            ->     ID: Final[str] = "id"

        _PyArrowConstantEntry(name='ADDRESS__CITY', value='address.city', wrapped=False)
            ->     ADDRESS__CITY: Final[str] = "address.city"

        _PyArrowConstantEntry(name='LONG_PATH', value='a' * 80, wrapped=True)
            ->     LONG_PATH: Final[str] = (
                       "aaaaaaaa..."
                   )
    """

    name: str = Field(
        description="Constant attribute name on the generated constants class.",
        examples=["ID", "ADDRESS__CITY"],
    )
    value: str = Field(
        description="Dotted PyArrow field path value.",
        examples=["id", "address.city"],
    )
    wrapped: bool = Field(
        description="Whether the assignment wraps onto a second line for line-length limits.",
        examples=[False, True],
    )


class _PyArrowConstantsSection(_FrozenPydanticModelBase):
    """One model's constants class emitted into a PyArrow constants module."""

    constants: tuple[_PyArrowConstantEntry, ...] = Field(
        description="Sorted constant entries emitted on the generated class.",
    )
    constants_class_name: str = Field(
        description="Generated Python constants class name.",
        examples=["UserPyArrowConstants"],
    )
    constants_class_wrapped: bool = Field(
        description="Whether the constants class header exceeds the Python line width.",
        examples=[False, True],
    )
    model_full_path: str = Field(
        description="Dotted module and qualified class name of the source model.",
        examples=["my_app.models.User"],
    )


class ConstantsFileGeneratorPyArrow(BaseConstantsGenerator):
    """Generate PyArrow constant Python modules via Jinja templates."""

    def generate_constants_content(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return rendered pyarrow_constants_*.py module content for config.

        Args:
            config: File configuration specifying models and constants formatting options.
            traversed_fields: Pre-traversed fields for the models in config.

        Returns:
            Rendered Python constants module source.
        """
        fields_by_root_model = self._group_fields_by_root_model(traversed_fields)
        sections = self._build_constants_sections(config, fields_by_root_model)
        model_paths = tuple(section.model_full_path for section in sections) or (
            config.file_name,
        )

        return self._jinja.render(
            "constants_pyarrow.py.j2",
            generated_at=(
                self._jinja.get_generated_at_timestamp()
                if config.style_config.write_generated_timestamps
                else None
            ),
            has_any_constants=any(section.constants for section in sections),
            model_paths=model_paths,
            sections=sections,
        )

    def _build_constant_entries(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> tuple[_PyArrowConstantEntry, ...]:
        """Build constant entries in the configured order from traversed leaf field paths.

        Nested structured containers (Pydantic models, dataclasses, TypedDicts, and lists thereof) are skipped (only their leaf
        children become constants). field_supplement_func siblings are included when set.

        Examples:
            traversed_fields ≈ (
                PtTraversedField(field_name='id', field_path='id', pt_type=PtType.INT, ...),
                PtTraversedField(
                    field_name='employees',
                    field_path='employees',
                    nested_model_name='Employee',
                    pt_type=PtType.LIST,
                    ...,
                ),
                PtTraversedField(
                    field_name='full_name',
                    field_path='employees.full_name',
                    pt_type=PtType.STR,
                    ...,
                ),
            )
                -> (
                    _PyArrowConstantEntry(name='ID', value='id', wrapped=False),
                    _PyArrowConstantEntry(
                        name='EMPLOYEES__FULL_NAME',
                        value='employees.full_name',
                        wrapped=False,
                    ),
                )

            traversed_fields ≈ (
                PtTraversedField(field_name='value', field_path='value', pt_type=PtType.STR, ...),
            )
            + field_supplement_func(PtFieldSupplementInput(field_name='value', type_hint=float)) -> {'value_percentile': {'type': 'float'}}
                -> (
                    _PyArrowConstantEntry(name='VALUE', value='value', wrapped=False),
                    _PyArrowConstantEntry(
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
    ) -> tuple[_PyArrowConstantEntry, ...]:
        """Turn field_paths into ordered name/value/wrapped constant entries.

        Examples:
            field_paths={'employees.full_name', 'id'}
                -> (
                    _PyArrowConstantEntry(name='ID', value='id', wrapped=False),
                    _PyArrowConstantEntry(
                        name='EMPLOYEES__FULL_NAME',
                        value='employees.full_name',
                        wrapped=False,
                    ),
                )

            field_paths={'value', 'value_percentile'}
                -> (
                    _PyArrowConstantEntry(name='VALUE', value='value', wrapped=False),
                    _PyArrowConstantEntry(
                        name='VALUE_PERCENTILE',
                        value='value_percentile',
                        wrapped=False,
                    ),
                )
        """
        name_transform_func = config.constants_config.name_transform_func
        constant_entries: list[_PyArrowConstantEntry] = []

        for field_path in (
            sorted(field_paths) if config.style_config.sort_keys else field_paths
        ):
            constant_name = name_transform_func(field_path)
            single_line = f'    {constant_name}: Final[str] = "{field_path}"'
            wrapped = len(single_line) > config.constants_config.line_length
            constant_entries.append(
                _PyArrowConstantEntry(
                    name=constant_name,
                    value=field_path,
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
                PtTraversedField(field_name='id', field_path='id', pt_type=PtType.INT, ...),
                PtTraversedField(
                    field_name='employees',
                    field_path='employees',
                    nested_model_name='Employee',
                    pt_type=PtType.LIST,
                    ...,
                ),
                PtTraversedField(
                    field_name='full_name',
                    field_path='employees.full_name',
                    pt_type=PtType.STR,
                    ...,
                ),
                PtTraversedField(
                    field_name='address',
                    field_path='address',
                    pt_type=PtType.PYDANTIC_MODEL,
                    ...,
                ),
                PtTraversedField(
                    field_name='city',
                    field_path='address.city',
                    pt_type=PtType.STR,
                    ...,
                ),
            )
                -> ('id', 'employees.full_name', 'address.city')
        """
        field_paths: dict[str, None] = {}
        all_field_paths = tuple(field.field_path for field in traversed_fields)

        for field in traversed_fields:
            # Skip MODEL containers that have nested children (e.g. address with address.city).
            # Empty nested classes still emit their own path so clients can reference the object.
            if field.pt_type.is_expandable_object():
                child_prefix = f"{field.field_path}."
                if any(path.startswith(child_prefix) for path in all_field_paths):
                    continue

            # Skip list[Model] containers (e.g. employees); keep leaf children (e.g. employees.full_name).
            if field.pt_type is PtType.LIST and field.nested_model_name is not None:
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

    def _build_constants_sections(
        self,
        config: PtFileConfig,
        fields_by_root_model: Mapping[str, Sequence[PtTraversedField]],
    ) -> tuple[_PyArrowConstantsSection, ...]:
        """Build one PyArrow constants section for each non-Enum model in config.models."""
        sections: list[_PyArrowConstantsSection] = []

        for model in config.models:
            if is_python_type.is_enum_type(model):
                # Generating Python constants for an enum would duplicate the enum itself.
                continue

            # Traversal applies should_skip_field before yielding model fields.
            model_fields = fields_by_root_model.get(model.__name__, ())
            constant_entries = self._build_constant_entries(config, model_fields)
            constants_class_name = f"{format_python_model_name(model)}PyArrowConstants"
            class_header = (
                f"class {constants_class_name}(metaclass=_ImmutableConstantsMeta):"
            )
            sections.append(
                _PyArrowConstantsSection(
                    constants=constant_entries,
                    constants_class_name=constants_class_name,
                    constants_class_wrapped=len(class_header) > 88,
                    model_full_path=format_model_full_path(model),
                )
            )

        return tuple(sections)

    def _group_fields_by_root_model(
        self,
        traversed_fields: Sequence[PtTraversedField],
    ) -> dict[str, list[PtTraversedField]]:
        """Group traversed fields by their top-level root_model_name."""
        fields_by_root_model: dict[str, list[PtTraversedField]] = {}

        for field in traversed_fields:
            fields_by_root_model.setdefault(field.root_model_name, []).append(field)

        return fields_by_root_model
