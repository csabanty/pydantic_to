"""Convert PtType values into Elasticsearch schema fragments."""

from __future__ import annotations

import sys
from collections.abc import Mapping
from enum import Enum
from typing import Any, cast

from typing_slop import get_python_type, get_type_hint

from pydantic_to.pt_config.pt_config import PtFileConfig
from pydantic_to.pt_custom_annotations import PtCustomElasticAnnotation
from pydantic_to.type_converters.base_type_converter import BaseTypeConverter

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm


class TypeConverterElastic(BaseTypeConverter[Mapping[str, Any]]):
    """Elasticsearch schema converter for core PtType values."""

    def convert_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Convert a type hint into an Elasticsearch mapping, applying Elastic annotations.

        Args:
            type_hint: Python type annotation to convert, e.g. list[str] or Annotated[str, PtElasticTextField].
            config: File configuration supplying default Elasticsearch mappings.

        Returns:
            Elasticsearch field mapping dict.

        Raises:
            ValueError: If multiple annotations replace the field mapping or an unmarked dict/Mapping is given.
            TypeError: If an attached Elasticsearch annotation is incompatible with the field type.

        Examples:
            >>> from typing import Annotated
            >>> from pydantic import BaseModel
            >>> from pydantic_to.pt_config.pt_config import PtFileConfig
            >>> from pydantic_to.pt_custom_annotations import PtElasticTextField

            >>> class User(BaseModel):
            ...     name: str

            >>> config = PtFileConfig(file_name="user", models=(User,))
            >>> converter = TypeConverterElastic()

            >>> converter.convert_type_hint(int, config)
            {'type': 'long'}

            >>> converter.convert_type_hint(Annotated[str, PtElasticTextField], config)
            {'type': 'text'}
        """
        elastic_annotations = PtCustomElasticAnnotation.get_valid_custom_annotations(
            type_hint, recursive=False
        )
        return self._convert_annotated_type_hint(
            type_hint,
            config,
            annotations=tuple(
                (
                    annotation.__name__,
                    annotation.get_new_default_mapping(type_hint),
                    annotation.modify_mapping,
                )
                for annotation in elastic_annotations
            ),
            output_name="Elasticsearch",
            value_name="mapping",
        )

    def _convert_any_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format opaque Any values using the configured mapping.

        Examples:
            Any -> {'type': 'object', 'enabled': False}
        """
        return config.elastic_config.default_any_mapping

    def _convert_bool_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format bool using the configured mapping.

        Examples:
            bool -> {'type': 'boolean'}
        """
        return config.elastic_config.default_bool_mapping

    def _convert_bytes_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format JSON-serialized bytes using the configured bytes mapping.

        Examples:
            bytes -> {'type': 'keyword', 'ignore_above': 8191}
        """
        return config.elastic_config.default_bytes_mapping

    def _convert_callable_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format Callable values using the configured mapping.

        Examples:
            Callable[[int], str] -> {'type': 'object', 'enabled': False}
        """
        return config.elastic_config.default_callable_mapping

    def _convert_complex_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format complex using the configured complex mapping.

        Examples:
            complex -> {'type': 'keyword'}
        """
        return config.elastic_config.default_complex_mapping

    def _convert_custom_object_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format arbitrary user types using the configured mapping.

        Examples:
            CustomClass -> {'type': 'object', 'enabled': False}
        """
        return config.elastic_config.default_custom_object_mapping

    def _convert_date_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format date using the configured mapping.

        Examples:
            date -> {'type': 'date'}
        """
        return config.elastic_config.default_date_mapping

    def _convert_datetime_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format datetime using the configured mapping.

        Examples:
            datetime -> {'type': 'date'}
        """
        return config.elastic_config.default_datetime_mapping

    def _convert_decimal_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format Decimal using the configured Decimal mapping.

        Examples:
            Decimal -> {'type': 'keyword'}
        """
        return config.elastic_config.default_decimal_mapping

    def _convert_dict_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format dict/Mapping fields using the configured mapping, or reject unmarked fields.

        An explicit field annotation takes precedence over the file's dictionary default.
        The default None requires an annotation instead of choosing a mapping implicitly.

        Examples:
            dict[str, float] -> ValueError
            Mapping[str, Any] -> ValueError
            Counter[str] -> ValueError
        """
        if config.elastic_config.default_dict_mapping is not None:
            return config.elastic_config.default_dict_mapping

        # Explicit field annotations are processed before this function is reached.
        raise ValueError(
            "Dictionary/Mapping fields require an explicit Elasticsearch annotation or default_dict_mapping. "
            f"Got type_hint={type_hint!r}. "
            "Wrap the field with Annotated[..., Marker] using a custom "
            "PtCustomElasticAnnotation or one of: "
            "PtElasticFlattenedDictField, PtElasticObjectField, "
            "or PtElasticNestedField."
        )

    def _convert_enum_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Map an Enum like the shared type of its member values.

        Examples:
            Color(str, Enum) -> configured string mapping
            Priority(IntEnum) -> {'type': 'long'}
        """
        return self.convert_type_hint(
            get_python_type.get_enum_value_type(cast("type[Enum]", type_hint)), config
        )

    def _convert_float_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format float using the configured numeric mapping.

        Examples:
            float -> {'type': 'double'}
        """
        return config.elastic_config.default_float_mapping

    def _convert_fraction_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format Fraction using the configured Fraction mapping.

        Examples:
            Fraction -> {'type': 'keyword'}
        """
        return config.elastic_config.default_fraction_mapping

    def _convert_int_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format int using the configured numeric mapping.

        Examples:
            int -> {'type': 'long'}
        """
        return config.elastic_config.default_int_mapping

    def _convert_ip_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format an IP address using the configured mapping.

        Examples:
            IPv4Address -> {'type': 'ip'}
            IPvAnyAddress -> {'type': 'ip'}
        """
        return config.elastic_config.default_ip_mapping

    def _convert_ip_range_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format an IP network using the configured mapping.

        Examples:
            IPv4Network -> {'type': 'ip_range'}
            IPvAnyNetwork -> {'type': 'ip_range'}
        """
        return config.elastic_config.default_ip_range_mapping

    def _convert_list_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Map list elements using the configured collection type for Pydantic models, dataclasses, or TypedDicts.

        Model collections default to nested; default_pt_model_collection_type='object' allows simpler queries.
        The properties bag lets SchemasFileGeneratorElastic fill child mappings from traversed fields.

        Examples:
            list[str]
                -> {'type': 'text', 'fields': {'keyword': {'ignore_above': 256, 'type': 'keyword'}}}
            list[int] -> {'type': 'long'}
            list[PtNestedExampleModel] -> {'type': 'nested', 'properties': {}}
        """
        element_mapping = self.convert_type_hint(
            get_type_hint.get_list_like_type_hint(type_hint), config
        )
        if (
            get_python_type.get_collection_model_types(type_hint)
            and element_mapping.get("type") == "object"
            and element_mapping.get("enabled") is not False
        ):
            return {
                **element_mapping,
                "type": config.elastic_config.default_pt_model_collection_type,
            }

        return element_mapping

    def _convert_literal_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Map a Literal like the shared type of its fixed values.

        Examples:
            Literal['a', 'b'] -> configured string mapping
            Literal[1, 2] -> {'type': 'long'}
        """
        return self.convert_type_hint(
            get_python_type.get_literal_value_type(type_hint), config
        )

    def _convert_none_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format standalone None fields using the configured mapping.

        Examples:
            NoneType -> {'type': 'object', 'enabled': False}
        """
        return config.elastic_config.default_none_mapping

    def _convert_pt_model_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format a Pydantic model, dataclass, or TypedDict using the configured mapping.

        Examples:
            PtNestedExampleModel -> {'type': 'object', 'properties': {}}
        """
        mapping = config.elastic_config.default_pt_model_mapping
        if (
            mapping.get("type") in ("object", "nested")
            and mapping.get("enabled") is not False
        ):
            return {**mapping, "properties": mapping.get("properties", {})}

        return mapping

    def _convert_set_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Map set/frozenset fields like their element type.

        Examples:
            set[str]
                -> {'type': 'text', 'fields': {'keyword': {'ignore_above': 256, 'type': 'keyword'}}}
            frozenset[int] -> {'type': 'long'}
        """
        element_mapping = self.convert_type_hint(
            get_type_hint.get_set_type_hint(type_hint), config
        )
        if (
            get_python_type.get_collection_model_types(type_hint)
            and element_mapping.get("type") == "object"
            and element_mapping.get("enabled") is not False
        ):
            return {
                **element_mapping,
                "type": config.elastic_config.default_pt_model_collection_type,
            }

        return element_mapping

    def _convert_str_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format str using the configured string mapping.

        Examples:
            str -> {'type': 'text', 'fields': {'keyword': {'ignore_above': 256, 'type': 'keyword'}}}
        """
        return config.elastic_config.default_string_mapping

    def _convert_str_secret_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format masked secrets using the configured mapping.

        Examples:
            SecretStr -> {'type': 'keyword', 'index': False, 'doc_values': False}
            SecretBytes -> {'type': 'keyword', 'index': False, 'doc_values': False}
        """
        return config.elastic_config.default_string_secret_mapping

    def _convert_url_type_hint(
        self,
        type_hint: TypeForm[object],
        config: PtFileConfig,
    ) -> Mapping[str, Any]:
        """Format AnyUrl using the configured URL mapping.

        Examples:
            AnyUrl -> {'type': 'keyword', 'ignore_above': 8191}
        """
        return config.elastic_config.default_url_mapping
