"""Generate Elasticsearch schema modules."""

from __future__ import annotations

import json
import logging
import tokenize
from collections.abc import Mapping, Sequence
from functools import cached_property
from io import StringIO
from typing import Any

from pydantic import Field
from typing_slop import is_python_type

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.output_generators.base_schemas_generator import BaseSchemasGenerator
from pydantic_to.pt_config.pt_config import PtFileConfig
from pydantic_to.pt_config.pt_config_fields import PtFieldSupplementInput
from pydantic_to.pt_custom_annotations import PtCustomElasticAnnotation
from pydantic_to.type_converters.type_converter_elastic import TypeConverterElastic
from pydantic_to.utils.naming_utils import (
    camel_to_screaming_snake,
    format_model_full_path,
)

_LOG = logging.getLogger(__name__)


class _ElasticSchemaSection(_FrozenPydanticModelBase):
    """One model's Elasticsearch schema + dynamic templates section."""

    dynamic_templates_body: str = Field(
        description="Rendered Python tuple body for dynamic templates, or empty string when none.",
        examples=['    {"scores": {"path_match": "scores.*"}}', ""],
    )
    model_full_path: str = Field(
        description="Dotted module and qualified class name of the source model.",
        examples=["my_app.models.User", "my_app.models.UserProfile"],
    )
    schemas_body: str = Field(
        description="Pretty-printed Python dict literal for Elasticsearch properties.",
        examples=['{\n    "id": {\n        "type": "long"\n    }\n}'],
    )
    schemas_const: str = Field(
        description="Module-level Elasticsearch schema constant name.",
        examples=["USER_ELASTIC_SCHEMAS"],
    )
    templates_const: str = Field(
        description="Module-level Elasticsearch dynamic templates constant name.",
        examples=["USER_ELASTIC_DYNAMIC_TEMPLATES"],
    )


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
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return rendered elastic_schemas_*.py module content for config.

        Args:
            config: File configuration specifying models and Elasticsearch options.
            traversed_fields: Pre-traversed fields for the models in config.

        Returns:
            Rendered Python Elasticsearch schemas module source.
        """
        fields_by_root_model = self._group_fields_by_root_model(traversed_fields)
        schema_sections = self._build_schema_sections(config, fields_by_root_model)
        model_paths = tuple(section.model_full_path for section in schema_sections) or (
            config.file_name,
        )

        return self._jinja.render(
            "schemas_elastic.py.j2",
            generated_at=(
                self._jinja.get_generated_at_timestamp()
                if config.style_config.write_generated_timestamps
                else None
            ),
            model_paths=model_paths,
            schemas=schema_sections,
        )

    def _append_annotation_dynamic_templates(
        self,
        field: PtTraversedField,
        dynamic_templates: list[dict[str, Any]],
    ) -> None:
        """Append dynamic templates contributed by the field's annotations.

        Mutates dynamic_templates in place by extending it with any template dicts returned by the field's annotations.
        """
        for annotation in PtCustomElasticAnnotation.get_valid_custom_annotations(
            field.type_hint
        ):
            dynamic_templates.extend(
                annotation.get_dynamic_templates(field.field_name, field.field_path)
            )

    def _assign_mapping_at_path(
        self,
        root_properties: dict[str, Any],
        field_path: str,
        mapping: Mapping[str, Any],
    ) -> None:
        """Add a field mapping under its parent objects, merging fields shared by union members.

        Mutates root_properties in place by inserting or merging mapping at field_path.

        Parent segments must already exist as object/nested mappings with a properties dict
        (as produced by convert_type_hint for BaseModel / list[BaseModel] fields).

        Examples:
            For count, add the mapping directly to root_properties.

            For address.city, find address at the root, open its properties,
            and add the city mapping there.

            If two union members both define address, keep the child fields from both.
            One can contribute city and the other postcode.
        """
        path_segments = field_path.split(".")
        current = root_properties

        # For details.address.city, open details, then address; city belongs in address.properties.
        for part in path_segments[:-1]:
            current = current[part]["properties"]

        # Two union members can contribute the same object path with different child fields.
        # Keep both sets of children, e.g. address.city and address.postcode.
        if path_segments[-1] in current:
            self._merge_union_variant_mapping(
                current[path_segments[-1]], mapping, field_path
            )
        else:
            current[path_segments[-1]] = self._copy_mapping(mapping)

    def _assign_supplemented_field_mappings(
        self,
        root_properties: dict[str, Any],
        config: PtFileConfig,
        field: PtTraversedField,
    ) -> None:
        """Write field_supplement_func sibling mappings next to field, when configured.

        Mutates root_properties in place by inserting any sibling mappings returned by config.fields_config.field_supplement_func.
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
        config: PtFileConfig,
        field: PtTraversedField,
    ) -> None:
        """Convert one traversed field into root_properties (+ optional templates/supplements).

        Mutates root_properties in place with the field's mapping and any supplemented sibling mappings,
        and mutates dynamic_templates in place with any templates from the field's annotations.
        """
        if self._has_opaque_parent_mapping(root_properties, field.field_path):
            return

        mapping = self._convert_traversed_field_mapping(field, config)
        self._assign_mapping_at_path(root_properties, field.field_path, mapping)
        self._append_annotation_dynamic_templates(field, dynamic_templates)
        self._assign_supplemented_field_mappings(root_properties, config, field)

    def _build_schema_properties(
        self,
        config: PtFileConfig,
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
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """convert_type_hint with field_name/type_hint context on ValueError."""
        try:
            return self._type_converter.convert_type_hint(field.type_hint, config)
        except ValueError as exc:
            raise ValueError(
                f"field_name={field.field_name!r} type_hint={field.type_hint!r}: {exc}"
            ) from exc

    def _copy_mapping(self, mapping: Mapping[str, Any]) -> dict[str, Any]:
        """Copy frozen config mapping trees before filling or merging child properties."""
        return {
            key: self._copy_mapping(value) if isinstance(value, Mapping) else value
            for key, value in mapping.items()
        }

    def _has_opaque_parent_mapping(
        self, root_properties: Mapping[str, Any], field_path: str
    ) -> bool:
        """Skip child mappings when a parent was explicitly mapped without properties.

        For example, a flattened or disabled model mapping stores the whole object;
        traversed child fields must not add their own mappings or dynamic templates.
        """
        current = root_properties
        for part in field_path.split(".")[:-1]:
            parent_mapping = current[part]
            if (
                parent_mapping.get("enabled") is False
                or "properties" not in parent_mapping
            ):
                return True

            current = parent_mapping["properties"]

        return False

    def _json_dumps_as_python_literal(self, value: object, config: PtFileConfig) -> str:
        """json.dumps then convert JSON literals to valid Python.

        Generated modules are Python source, so JSON true/false/null must become
        True/False/None. MappingProxyType defaults from PtElasticConfig are
        converted via default= so shared frozen mappings stay JSON-serializable.
        """
        # Prefer stdlib json over faster libraries like orjson to reduce external deps
        #
        # Use the standard serializer for layout; only translate unquoted JSON literal tokens.
        # Replacing substrings would corrupt strings such as "example: true" and miss booleans inside arrays.
        json_content = json.dumps(
            value,
            default=_json_dumps_mapping_default,
            indent=config.style_config.json_indent,
            sort_keys=config.style_config.sort_keys,
        )
        python_literals = {"true": "True", "false": "False", "null": "None"}
        return tokenize.untokenize(
            token._replace(string=python_literals[token.string])
            if token.type == tokenize.NAME and token.string in python_literals
            else token
            for token in tokenize.generate_tokens(StringIO(json_content).readline)
        )

    def _merge_union_variant_mapping(
        self, current: dict[str, Any], mapping: Mapping[str, Any], field_path: str
    ) -> None:
        """Merge mappings contributed by union members at the same field path.

        Mutates current in place by merging any nested child properties from mapping into current['properties'].

        Examples:
            An address with city and an address with postcode become one address with both fields.
            A text field and an integer field at the same path raise ValueError.
        """
        current_options = {
            key: value for key, value in current.items() if key != "properties"
        }
        mapping_options = {
            key: value for key, value in mapping.items() if key != "properties"
        }
        if current_options != mapping_options:
            raise ValueError(
                f"Incompatible Elasticsearch mappings at {field_path!r}: {current!r} and {dict(mapping)!r}"
            )

        if "properties" in mapping:
            properties = current.setdefault("properties", {})
            for name, child_mapping in mapping["properties"].items():
                if name in properties:
                    self._merge_union_variant_mapping(
                        properties[name], child_mapping, f"{field_path}.{name}"
                    )
                else:
                    properties[name] = self._copy_mapping(child_mapping)

    def _build_schema_section(
        self,
        config: PtFileConfig,
        model_name: str,
        model_full_path: str,
        schema_properties: Mapping[str, Any],
        dynamic_templates: Sequence[Mapping[str, Any]] = (),
    ) -> _ElasticSchemaSection:
        """Build one rendered schema section for model_name.

        Examples:
            model_name='User', schema_properties={'id': {'type': 'long'}}
                -> USER_ELASTIC_SCHEMAS = ({ "id": ... })
            dynamic_templates=({'path_match': 'scores.*'},)
                -> tuple body without [ ]
        """
        screaming_name = camel_to_screaming_snake(model_name)
        schemas_const = f"{screaming_name}_ELASTIC_SCHEMAS"
        templates_const = f"{screaming_name}_ELASTIC_DYNAMIC_TEMPLATES"

        dynamic_templates_body = ""
        if dynamic_templates:
            # Strip JSON array brackets to emit a Python tuple literal body.
            dynamic_templates_body = self._json_dumps_as_python_literal(
                list(dynamic_templates), config
            )[1:-1].rstrip()

        return _ElasticSchemaSection(
            dynamic_templates_body=dynamic_templates_body,
            model_full_path=model_full_path,
            schemas_body=self._json_dumps_as_python_literal(schema_properties, config),
            schemas_const=schemas_const,
            templates_const=templates_const,
        )

    def _build_schema_sections(
        self,
        config: PtFileConfig,
        fields_by_root_model: Mapping[str, Sequence[PtTraversedField]],
    ) -> tuple[_ElasticSchemaSection, ...]:
        """Build one Elasticsearch schema section for each non-Enum model in config.models."""
        schema_sections: list[_ElasticSchemaSection] = []

        for model in config.models:
            if is_python_type.is_enum_type(model):
                _LOG.warning(
                    "Skipping top-level Enum %s for Elasticsearch schema generation (file_name=%s): "
                    "top-level enums are only supported for TypeScript constant generation.",
                    format_model_full_path(model),
                    config.file_name,
                )
                continue

            model_fields = fields_by_root_model.get(model.__name__, ())
            schema_properties, dynamic_templates = self._build_schema_properties(
                config, model_fields
            )
            schema_sections.append(
                self._build_schema_section(
                    config,
                    model.__name__,
                    format_model_full_path(model),
                    schema_properties,
                    dynamic_templates,
                )
            )

        return tuple(schema_sections)

    def _group_fields_by_root_model(
        self,
        traversed_fields: Sequence[PtTraversedField],
    ) -> dict[str, list[PtTraversedField]]:
        """Group traversed fields by their top-level root_model_name."""
        fields_by_root_model: dict[str, list[PtTraversedField]] = {}

        for field in traversed_fields:
            fields_by_root_model.setdefault(field.root_model_name, []).append(field)

        return fields_by_root_model
