"""Elasticsearch-specific config for pydantic_to schema generation."""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import Any, Literal

from pydantic import Field, field_validator

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase


def _freeze_mapping(value: Mapping[str, Any]) -> MappingProxyType[str, Any]:
    """Deep-freeze a mapping tree so nested mapping values are also immutable."""
    return MappingProxyType(
        {
            key: _freeze_mapping(item) if isinstance(item, Mapping) else item
            for key, item in value.items()
        }
    )


class PtElasticConfig(_FrozenPydanticModelBase):
    """Elasticsearch-specific options for pydantic_to generation.

    Holds Elasticsearch concerns that do not apply to other output types.
    """

    default_any_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "object", "enabled": False},
        validate_default=True,
        description="Default Elasticsearch mapping used for Any fields.",
        examples=[{"type": "object", "enabled": False}],
    )
    default_bool_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "boolean"},
        validate_default=True,
        description="Default Elasticsearch mapping used for bool fields.",
        examples=[{"type": "boolean", "index": False}],
    )
    default_bytes_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "keyword", "ignore_above": 8191},
        validate_default=True,
        description="Default Elasticsearch mapping used for bytes serialized as strings. Use binary only for Base64-encoded data.",
        examples=[{"type": "keyword", "ignore_above": 8191}, {"type": "binary"}],
    )
    default_callable_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "object", "enabled": False},
        validate_default=True,
        description="Default Elasticsearch mapping used for callable fields.",
        examples=[{"type": "object", "enabled": False}],
    )
    default_complex_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "keyword"},
        validate_default=True,
        description="Default Elasticsearch mapping used for complex numbers serialized as strings, allowing exact matching.",
        examples=[{"type": "keyword"}, {"type": "text"}],
    )
    default_custom_object_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "object", "enabled": False},
        validate_default=True,
        description="Default Elasticsearch mapping used for custom object fields.",
        examples=[{"type": "object", "enabled": False}, {"type": "flattened"}],
    )
    default_date_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "date"},
        validate_default=True,
        description="Default Elasticsearch mapping used for date fields.",
        examples=[{"type": "date", "format": "strict_date"}],
    )
    default_datetime_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "date"},
        validate_default=True,
        description="Default Elasticsearch mapping used for datetime fields.",
        examples=[{"type": "date"}, {"type": "date_nanos"}],
    )
    default_decimal_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "keyword"},
        validate_default=True,
        description="Default Elasticsearch mapping used for Decimal strings, preserving precision for exact matching.",
        examples=[
            {"type": "keyword"},
            {"type": "scaled_float", "scaling_factor": 100.0},
            {"type": "double"},
        ],
    )
    default_dict_mapping: Mapping[str, Any] | None = Field(
        default=None,
        validate_default=True,
        description="Default Elasticsearch mapping used for dictionaries. None requires an explicit field annotation.",
        examples=[None, {"type": "flattened"}, {"type": "object"}, {"type": "nested"}],
    )
    default_float_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "double"},
        validate_default=True,
        description="Default Elasticsearch mapping used for float fields.",
        examples=[
            {"type": "double"},
            {"type": "float"},
            {"type": "scaled_float", "scaling_factor": 100.0},
        ],
    )
    default_fraction_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "keyword"},
        validate_default=True,
        description="Default Elasticsearch mapping used for Fraction fields, independently of Decimal fields.",
        examples=[{"type": "keyword"}, {"type": "double"}],
    )
    default_int_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "long"},
        validate_default=True,
        description="Default Elasticsearch mapping used for int fields.",
        examples=[{"type": "long"}, {"type": "integer"}, {"type": "unsigned_long"}],
    )
    default_ip_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "ip"},
        validate_default=True,
        description="Default Elasticsearch mapping used for IP address fields.",
        examples=[{"type": "ip", "index": False}],
    )
    default_ip_range_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "ip_range"},
        validate_default=True,
        description="Default Elasticsearch mapping used for IP network fields.",
        examples=[{"type": "ip_range", "index": False}],
    )
    default_none_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"enabled": False, "type": "object"},
        validate_default=True,
        description="Default Elasticsearch mapping used for standalone None fields.",
        examples=[{"type": "object", "enabled": False}],
    )
    default_pt_model_collection_type: Literal["nested", "object"] = Field(
        default="nested",
        description=(
            "Elasticsearch mapping type for collections of structured models. "
            "Nested keeps sibling fields associated; object allows simpler queries when sibling associations do not matter."
        ),
        examples=["nested", "object"],
    )
    default_pt_model_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "object", "properties": {}},
        validate_default=True,
        description="Default Elasticsearch mapping used for Pydantic models, dataclasses, and TypedDicts.",
        examples=[
            {"type": "object", "dynamic": "strict"},
            {"type": "object", "enabled": False},
            {"type": "flattened"},
        ],
    )
    default_string_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {
            "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
            "type": "text",
        },
        validate_default=True,
        description="Default Elasticsearch mapping used for ordinary strings. The keyword subfield skips values longer than 256 characters.",
        examples=[
            {"type": "keyword"},
            {"type": "text"},
            {
                "type": "text",
                "fields": {"keyword": {"type": "keyword", "ignore_above": 256}},
            },
        ],
    )
    default_string_secret_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {
            "doc_values": False,
            "index": False,
            "type": "keyword",
        },
        validate_default=True,
        description="Default Elasticsearch mapping used for masked secret fields.",
        examples=[{"type": "keyword", "index": False, "doc_values": False}],
    )
    default_url_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "keyword", "ignore_above": 8191},
        validate_default=True,
        description="Default Elasticsearch mapping used for URL strings, allowing exact matching and aggregations.",
        examples=[
            {"type": "keyword", "ignore_above": 8191},
            {
                "type": "text",
                "fields": {"keyword": {"type": "keyword", "ignore_above": 8191}},
            },
        ],
    )

    @field_validator(
        "default_any_mapping",
        "default_bool_mapping",
        "default_bytes_mapping",
        "default_callable_mapping",
        "default_complex_mapping",
        "default_custom_object_mapping",
        "default_date_mapping",
        "default_datetime_mapping",
        "default_decimal_mapping",
        "default_dict_mapping",
        "default_float_mapping",
        "default_fraction_mapping",
        "default_int_mapping",
        "default_ip_mapping",
        "default_ip_range_mapping",
        "default_none_mapping",
        "default_pt_model_mapping",
        "default_string_mapping",
        "default_string_secret_mapping",
        "default_url_mapping",
        mode="after",
    )
    @classmethod
    def _freeze_default_mapping(
        cls, value: Mapping[str, Any] | None
    ) -> MappingProxyType[str, Any] | None:
        """Freeze default mapping trees at init so shared converter returns stay immutable."""
        return None if value is None else _freeze_mapping(value)
