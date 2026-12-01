"""Generate Elasticsearch constant modules."""

from __future__ import annotations

from collections.abc import Collection, Sequence

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from pydantic_to.dtos.internal_dtos import PtTraversedField, PtType
from pydantic_to.dtos.pt_config import PydanticToFileConfig
from pydantic_to.output_generators.base_constants_generator import (
    BaseConstantsGenerator,
)


class _ElasticConstantEntry(_FrozenPydanticModelBase):
    """One constant emitted into an elastic constants module.

    Examples:
        _ElasticConstantEntry(name='ID', value='id', wrapped=False)
            ->     ID = "id"

        _ElasticConstantEntry(name='ADDRESS__CITY', value='address.city', wrapped=False)
            ->     ADDRESS__CITY = "address.city"

        _ElasticConstantEntry(name='LONG_PATH', value='a' * 80, wrapped=True)
            ->     LONG_PATH = (
                       "aaaaaaaa..."
                   )
    """

    name: str
    value: str
    wrapped: bool


class ConstantsFileGeneratorElastic(BaseConstantsGenerator):
    """Generate Elasticsearch constant Python modules via Jinja templates."""

    def generate_constants_content(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return elastic_constants_*.py module content for config."""
        constant_entries = self._build_constant_entries(config, traversed_fields)
        return self._jinja.render(
            "constants_elastic.py.j2",
            file_name=config.file_name,
            constants_class_name=f"{config.file_name.upper()}_CONSTANTS",
            constants=constant_entries,
        )

    def _build_constant_entries(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> tuple[_ElasticConstantEntry, ...]:
        """Build sorted constant entries from traversed leaf field paths.

        Nested PtType.PYDANTIC_MODEL and list[Model] containers are skipped (only their leaf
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
                    _ElasticConstantEntry(name='ID', value='id', wrapped=False),
                    _ElasticConstantEntry(
                        name='EMPLOYEES__FULL_NAME',
                        value='employees.full_name',
                        wrapped=False,
                    ),
                )

            traversed_fields ≈ (
                PtTraversedField(field_name='value', field_path='value', pt_type=PtType.STR, ...),
            )
            + field_supplement_func('value', ...) -> {'value_percentile': {'type': 'float'}}
                -> (
                    _ElasticConstantEntry(name='VALUE', value='value', wrapped=False),
                    _ElasticConstantEntry(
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
    ) -> tuple[_ElasticConstantEntry, ...]:
        """Turn field_paths into sorted name/value/wrapped constant entries.

        Examples:
            field_paths={'employees.full_name', 'id'}
                -> (
                    _ElasticConstantEntry(name='ID', value='id', wrapped=False),
                    _ElasticConstantEntry(
                        name='EMPLOYEES__FULL_NAME',
                        value='employees.full_name',
                        wrapped=False,
                    ),
                )

            field_paths={'value', 'value_percentile'}
                -> (
                    _ElasticConstantEntry(name='VALUE', value='value', wrapped=False),
                    _ElasticConstantEntry(
                        name='VALUE_PERCENTILE',
                        value='value_percentile',
                        wrapped=False,
                    ),
                )
        """
        name_transform_func = config.constants_config.name_transform_func
        constant_entries: list[_ElasticConstantEntry] = []

        for field_path in sorted(field_paths):
            constant_name = name_transform_func(field_path)
            single_line = f'    {constant_name} = "{field_path}"'
            wrapped = not (
                (len(field_path) >= 79)
                or (len(single_line) <= config.constants_config.line_length)
            )
            constant_entries.append(
                _ElasticConstantEntry(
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
                -> frozenset({'id', 'employees.full_name', 'address.city'})
        """
        field_paths: set[str] = set()
        all_field_paths = tuple(field.field_path for field in traversed_fields)

        for field in traversed_fields:
            # Skip MODEL containers that have nested children (e.g. address with address.city).
            # Empty nested models still emit their own path so clients can reference the object.
            if field.pt_type.is_expandable_object():
                child_prefix = f"{field.field_path}."
                if any(path.startswith(child_prefix) for path in all_field_paths):
                    continue

            # Skip list[Model] containers (e.g. employees); keep leaf children (e.g. employees.full_name).
            if field.pt_type is PtType.LIST and field.nested_model_name is not None:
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
