"""Convert PtType values into Elasticsearch schema fragments."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from pydantic_to.dtos.pt_config import PydanticToFileConfig
from pydantic_to.type_annotations import PydanticToElasticAnnotation
from pydantic_to.type_converters.base_type_converter import BaseTypeConverter
from typing_utils import (
    get_enum_value_type,
    get_list_element_expandable_model_type,
    get_list_element_type,
    get_literal_value_type,
    get_set_element_type,
)


class TypeConverterElastic(BaseTypeConverter[Mapping[str, Any]]):
    """Elasticsearch schema converter for core PtType values."""

    def convert_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Convert a full type hint, including PydanticToElastic annotations.

        Examples:
            convert_type_hint(list[str], config)
                -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
            convert_type_hint(Annotated[Mapping[str, float], PydanticToElasticFlattenedDictField], config)
                -> {'type': 'flattened'}
            convert_type_hint(Annotated[str, PydanticToElasticBigTextField], config)
                -> {'type': 'text'}
            convert_type_hint(Annotated[str, PydanticToElasticSkipIndexedSearch], config)
                -> {'type': 'text', 'fields': {...}, 'index': False}
            convert_type_hint(dict[str, float], config) -> ValueError
            convert_type_hint(Any, config) -> {'type': 'object', 'enabled': False}
        """
        annotations = PydanticToElasticAnnotation.get_annotations(type_hint)
        replacement_mappings: list[tuple[str, Mapping[str, Any]]] = []

        for annotation in annotations:
            annotation.validate_type_hint(type_hint)
            replacement_mapping = annotation.get_mapping(type_hint)
            if replacement_mapping is not None:
                replacement_mappings.append((annotation.__name__, replacement_mapping))

        if len(replacement_mappings) > 1:
            annotation_names = tuple(name for name, _mapping in replacement_mappings)
            raise ValueError(
                "Only one Elasticsearch annotation can replace a field mapping; "
                f"got annotations={annotation_names!r} for type_hint={type_hint!r}"
            )

        mapping = (
            replacement_mappings[0][1]
            if replacement_mappings
            else super().convert_type_hint(type_hint, config)
        )
        for annotation in annotations:
            mapping = annotation.modify_mapping(type_hint, mapping)

        return mapping

    def _convert_any_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Store opaque Any values without indexing their structure.

        Examples:
            Any -> {'type': 'object', 'enabled': False}
        """
        return {"type": "object", "enabled": False}

    def _convert_bool_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format bool as an Elasticsearch boolean field.

        Examples:
            bool -> {'type': 'boolean'}
        """
        return {"type": "boolean"}

    def _convert_bytes_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format JSON-serialized bytes using the configured string mapping.

        Examples:
            bytes -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
        """
        return config.elastic_config.default_string_mapping

    def _convert_callable_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Store Callable values without indexing their structure.

        Examples:
            Callable[[int], str] -> {'type': 'object', 'enabled': False}
        """
        return {"type": "object", "enabled": False}

    def _convert_complex_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format complex like str (text + keyword).

        Examples:
            complex -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
        """
        return config.elastic_config.default_string_mapping

    def _convert_custom_object_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Store arbitrary user types without indexing their structure.

        Examples:
            CustomClass -> {'type': 'object', 'enabled': False}
        """
        return {"type": "object", "enabled": False}

    def _convert_date_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format date as an Elasticsearch date field.

        Examples:
            date -> {'type': 'date'}
        """
        return {"type": "date"}

    def _convert_datetime_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format datetime as an Elasticsearch date field.

        Examples:
            datetime -> {'type': 'date'}
        """
        return {"type": "date"}

    def _convert_decimal_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format Decimal using the configured numeric mapping.

        Examples:
            Decimal -> {'type': 'double'}
        """
        return config.elastic_config.default_decimal_mapping

    def _convert_dict_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Reject unmarked dict/Mapping fields; annotations are required.

        Examples:
            dict[str, float] -> ValueError
            Mapping[str, Any] -> ValueError
            Counter[str] -> ValueError
        """
        # explicit dict mappings are processed before this function is reached
        raise ValueError(
            "Dictionary/Mapping fields require an explicit Elasticsearch annotation. "
            f"Got type_hint={type_hint!r}. "
            "Wrap the field with Annotated[..., Marker] using a custom "
            "PydanticToElasticAnnotation or one of: "
            "PydanticToElasticFlattenedDictField, PydanticToElasticObjectField, "
            "or PydanticToElasticNestedField."
        )

    def _convert_enum_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Map an Enum like the shared type of its member values.

        Examples:
            Color(str, Enum) -> configured string mapping
            Priority(IntEnum) -> {'type': 'long'}
        """
        return self.convert_type_hint(get_enum_value_type(type_hint), config)

    def _convert_float_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format float using the configured numeric mapping.

        Examples:
            float -> {'type': 'double'}
        """
        return config.elastic_config.default_float_mapping

    def _convert_int_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format int as an Elasticsearch long field.

        Examples:
            int -> {'type': 'long'}
        """
        return {"type": "long"}

    def _convert_ip_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format an IP address as an Elasticsearch ip field.

        Examples:
            IPv4Address -> {'type': 'ip'}
            IPvAnyAddress -> {'type': 'ip'}
        """
        return {"type": "ip"}

    def _convert_ip_range_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format an IP network as an Elasticsearch ip_range field.

        Examples:
            IPv4Network -> {'type': 'ip_range'}
            IPvAnyNetwork -> {'type': 'ip_range'}
        """
        return {"type": "ip_range"}

    def _convert_list_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Map list fields like their element type; nest lists of models.

        list[Model] returns an empty properties bag so SchemasFileGeneratorElastic can
        fill nested child mappings from traversed fields.

        Examples:
            list[str]
                -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
            list[int] -> {'type': 'long'}
            list[PtNestedExampleModel] -> {'type': 'nested', 'properties': {}}
        """
        if get_list_element_expandable_model_type(type_hint) is not None:
            return {"type": "nested", "properties": {}}

        return self.convert_type_hint(get_list_element_type(type_hint), config)

    def _convert_literal_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Map a Literal like the shared type of its fixed values.

        Examples:
            Literal['a', 'b'] -> configured string mapping
            Literal[1, 2] -> {'type': 'long'}
        """
        return self.convert_type_hint(get_literal_value_type(type_hint), config)

    def _convert_none_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Store standalone None fields without indexing structure.

        Examples:
            NoneType -> {'type': 'object', 'enabled': False}
        """
        return {"enabled": False, "type": "object"}

    def _convert_pydantic_model_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Return an object shell with an empty properties bag for nested fill-in.

        Examples:
            PtNestedExampleModel -> {'type': 'object', 'properties': {}}
        """
        return {"type": "object", "properties": {}}

    def _convert_set_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Map set/frozenset fields like their element type.

        Examples:
            set[str]
                -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
            frozenset[int] -> {'type': 'long'}
        """
        return self.convert_type_hint(get_set_element_type(type_hint), config)

    def _convert_str_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format str as text with a keyword multi-field.

        Examples:
            str -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
        """
        return config.elastic_config.default_string_mapping

    def _convert_str_secret_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Store masked secrets without indexing or doc values.

        Examples:
            SecretStr -> {'type': 'keyword', 'index': False, 'doc_values': False}
            SecretBytes -> {'type': 'keyword', 'index': False, 'doc_values': False}
        """
        return {"doc_values": False, "index": False, "type": "keyword"}

    def _convert_url_type_hint(
        self,
        type_hint: object,
        config: PydanticToFileConfig,
    ) -> Mapping[str, Any]:
        """Format AnyUrl like str (text + keyword).

        Examples:
            AnyUrl -> {'type': 'text', 'fields': {'keyword': {'type': 'keyword'}}}
        """
        return config.elastic_config.default_string_mapping
