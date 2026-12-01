"""Elasticsearch-specific config for pydantic_to schema generation."""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType
from typing import Any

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


class PydanticToElasticConfig(_FrozenPydanticModelBase):
    """Elasticsearch-specific options for pydantic_to generation.

    Holds Elasticsearch concerns that do not apply to other output types.
    """

    default_decimal_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {
            "fields": {"keyword": {"type": "keyword"}},
            "type": "text",
        },
        description="Default Elasticsearch mapping used for Decimal and Fraction fields.",
    )
    default_float_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {"type": "double"},
        description="Default Elasticsearch mapping used for float fields.",
    )
    default_string_mapping: Mapping[str, Any] = Field(
        default_factory=lambda: {
            "fields": {"keyword": {"type": "keyword"}},
            "type": "text",
        },
        description="Default Elasticsearch mapping used for ordinary string-like fields.",
    )

    @field_validator(
        "default_decimal_mapping",
        "default_float_mapping",
        "default_string_mapping",
        mode="after",
    )
    @classmethod
    def _freeze_default_mapping(
        cls, value: Mapping[str, Any]
    ) -> MappingProxyType[str, Any]:
        """Freeze default mapping trees at init so shared converter returns stay immutable."""
        return _freeze_mapping(value)
