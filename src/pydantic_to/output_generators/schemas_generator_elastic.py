"""Generate Elasticsearch schema modules."""

from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from functools import cached_property
from typing import Any

from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.dtos.pt_config import PydanticToFileConfig
from pydantic_to.output_generators.base_schemas_generator import BaseSchemasGenerator
from pydantic_to.type_annotations import PydanticToElasticAnnotation
from pydantic_to.type_converters.type_converter_elastic import TypeConverterElastic


def _json_dumps_mapping_default(value: object) -> dict[Any, Any]:
    """Convert MappingProxyType / Mapping leaves for json.dumps serialization."""
    if isinstance(value, Mapping):
        return dict(value)

    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


class SchemasFileGeneratorElastic(BaseSchemasGenerator):
    """Generate Elasticsearch schema Python modules via Jinja templates."""

    _type_converter = cached_property(lambda self: TypeConverterElastic())

    def generate_schemas_content(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return elastic_schemas_*.py module content for config."""
        schema_properties, dynamic_templates = self._build_schema_properties(
            config, traversed_fields
        )
        return self._render_schemas_file(
            config.file_name, schema_properties, dynamic_templates
        )

    def _append_annotation_dynamic_templates(
        self,
        field: PtTraversedField,
        dynamic_templates: list[dict[str, Any]],
    ) -> None:
        """Append dynamic templates contributed by the field's annotations."""
        for annotation in PydanticToElasticAnnotation.get_annotations(field.type_hint):
            annotation.validate_type_hint(field.type_hint)
            dynamic_templates.extend(
                annotation.get_dynamic_templates(field.field_name, field.field_path)
            )

    def _assign_mapping_at_path(
        self,
        root_properties: dict[str, Any],
        field_path: str,
        mapping: Mapping[str, Any],
    ) -> None:
        """Write mapping into root_properties at field_path, walking parent properties bags.

        Parent segments must already exist as object/nested mappings with a properties dict
        (as produced by convert_type_hint for BaseModel / list[BaseModel] fields).

        Examples:
            root={}, field_path='count', mapping={'type': 'long'}
                -> root == {'count': {'type': 'long'}}

            root={'nested': {'type': 'object', 'properties': {}}}
            field_path='nested.flag', mapping={'type': 'boolean'}
                -> root['nested']['properties']['flag'] == {'type': 'boolean'}
        """
        parts = field_path.split(".")
        current = root_properties

        for part in parts[:-1]:
            current = current[part]["properties"]

        current[parts[-1]] = mapping

    def _assign_supplemented_field_mappings(
        self,
        root_properties: dict[str, Any],
        config: PydanticToFileConfig,
        field: PtTraversedField,
    ) -> None:
        """Write field_supplement_func sibling mappings next to field, when configured."""
        if config.fields_config.field_supplement_func is None:
            return

        supplemented_fields = config.fields_config.field_supplement_func(
            field.field_name, field.type_hint
        )
        if supplemented_fields is None:
            return

        path_prefix = field.field_path[: -len(field.field_name)]
        for supplemented_name, supplemented_mapping in supplemented_fields.items():
            self._assign_mapping_at_path(
                root_properties,
                f"{path_prefix}{supplemented_name}",
                dict(supplemented_mapping),
            )

    def _assign_traversed_field(
        self,
        root_properties: dict[str, Any],
        dynamic_templates: list[dict[str, Any]],
        config: PydanticToFileConfig,
        field: PtTraversedField,
    ) -> None:
        """Convert one traversed field into root_properties (+ optional templates/supplements)."""
        mapping = self._convert_traversed_field_mapping(field, config)
        self._assign_mapping_at_path(root_properties, field.field_path, mapping)
        self._append_annotation_dynamic_templates(field, dynamic_templates)
        self._assign_supplemented_field_mappings(root_properties, config, field)

    def _build_schema_properties(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> tuple[dict[str, Any], tuple[dict[str, Any], ...]]:
        """Assemble ES properties + dynamic_templates from traversed fields.

        Walks fields in traverser order (parents before children). Each field is converted
        via TypeConverterElastic, then written at its dotted path. Child paths like
        nested.flag land under the parent nested.properties bag.

        Examples:
            fields: count:int, nested:PtNested, nested.flag:bool

            after count ->
                {'count': {'type': 'long'}}
            after nested ->
                {'count': {'type': 'long'}, 'nested': {'type': 'object', 'properties': {}}}
            after nested.flag ->
                {
                    'count': {'type': 'long'},
                    'nested': {
                        'type': 'object',
                        'properties': {'flag': {'type': 'boolean'}},
                    },
                }
        """
        properties: dict[str, Any] = {}
        dynamic_templates: list[dict[str, Any]] = []

        for field in traversed_fields:
            self._assign_traversed_field(properties, dynamic_templates, config, field)

        return properties, tuple(dynamic_templates)

    def _convert_traversed_field_mapping(
        self,
        field: PtTraversedField,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """convert_type_hint with field_name/type_hint context on ValueError."""
        try:
            return self._type_converter.convert_type_hint(field.type_hint, config)
        except ValueError as exc:
            raise ValueError(
                f"field_name={field.field_name!r} type_hint={field.type_hint!r}: {exc}"
            ) from exc

    def _json_dumps_as_python_literal(self, value: object) -> str:
        """json.dumps then convert JSON literals to valid Python.

        Generated modules are Python source, so JSON true/false/null must become
        True/False/None. MappingProxyType defaults from PydanticToElasticConfig are
        converted via default= so shared frozen mappings stay JSON-serializable.
        """
        # Prefer stdlib json over orjson here: orjson only supports 2-space indent
        # (OPT_INDENT_2), and generated elastic schemas use indent=4.
        return (
            json.dumps(
                value,
                default=_json_dumps_mapping_default,
                indent=4,
                sort_keys=True,
            )
            .replace(": true", ": True")
            .replace(": false", ": False")
            .replace(": null", ": None")
        )

    def _render_schemas_file(
        self,
        file_name: str,
        schema_properties: Mapping[str, Any],
        dynamic_templates: Sequence[Mapping[str, Any]] = (),
    ) -> str:
        """Render an elastic_schemas_*.py module for file_name.

        Examples:
            schema_properties={'id': {'type': 'long'}}
                -> USER_SCHEMAS = ({ "id": ... })
            dynamic_templates=({'path_match': 'scores.*'},)
                -> tuple body without [ ]
        """
        schemas_const = f"{file_name.upper()}_SCHEMAS"
        templates_const = f"{file_name.upper()}_DYNAMIC_TEMPLATES"
        sorted_schemas = {
            key: schema_properties[key] for key in sorted(schema_properties.keys())
        }

        dynamic_templates_body = ""
        if dynamic_templates:
            # Strip JSON array brackets to emit a Python tuple literal body.
            dynamic_templates_body = self._json_dumps_as_python_literal(
                list(dynamic_templates)
            )[1:-1].rstrip()

        return self._jinja.render(
            "schemas_elastic.py.j2",
            file_name=file_name,
            schemas_const=schemas_const,
            schemas_body=self._json_dumps_as_python_literal(sorted_schemas),
            templates_const=templates_const,
            dynamic_templates_body=dynamic_templates_body,
        )
