"""Tests for pydantic_to.pt_config.pt_config_elastic."""

from __future__ import annotations

from types import MappingProxyType
from typing import Any

import pytest
from pydantic import ValidationError

from pydantic_to.pt_config import PtElasticConfig, PtTypescriptConfig
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtElasticConfigFactory,
)


def test_default_mappings_are_immutable() -> None:
    """Default elastic mapping trees should be deep-frozen MappingProxyType values."""
    mutable_string_mapping = {
        "fields": {"keyword": {"type": "keyword"}},
        "type": "text",
    }
    config = TestPtElasticConfigFactory.build(
        default_decimal_mapping={"scaling_factor": 1000.0, "type": "scaled_float"},
        default_float_mapping={"type": "double"},
        default_string_mapping=mutable_string_mapping,
    )

    assert type(config.default_decimal_mapping) is MappingProxyType
    assert type(config.default_float_mapping) is MappingProxyType
    assert type(config.default_string_mapping) is MappingProxyType
    assert type(config.default_string_mapping["fields"]) is MappingProxyType
    assert type(config.default_string_mapping["fields"]["keyword"]) is MappingProxyType
    assert config.default_string_mapping == {
        "fields": {"keyword": {"type": "keyword"}},
        "type": "text",
    }
    assert config.default_decimal_mapping == {
        "scaling_factor": 1000.0,
        "type": "scaled_float",
    }
    assert config.default_float_mapping == {"type": "double"}

    with pytest.raises(TypeError):
        config.default_string_mapping["type"] = "keyword"  # type: ignore[index]  # intentionally mutating read-only MappingProxyType to assert TypeError

    with pytest.raises(TypeError):
        config.default_string_mapping["fields"]["keyword"] = {"type": "text"}  # type: ignore[index]  # intentionally mutating read-only MappingProxyType to assert TypeError

    # Caller-owned input dicts remain mutable; only the stored config values are frozen.
    mutable_string_mapping["type"] = "keyword"
    assert config.default_string_mapping["type"] == "text"


@pytest.mark.parametrize(
    ("field_name", "expected"),
    (
        ("any", {"type": "object", "enabled": False}),
        ("bool", {"type": "boolean"}),
        ("bytes", {"ignore_above": 8191, "type": "keyword"}),
        ("callable", {"type": "object", "enabled": False}),
        ("complex", {"type": "keyword"}),
        ("custom_object", {"type": "object", "enabled": False}),
        ("date", {"type": "date"}),
        ("datetime", {"type": "date"}),
        ("decimal", {"type": "keyword"}),
        ("float", {"type": "double"}),
        ("fraction", {"type": "keyword"}),
        ("int", {"type": "long"}),
        ("ip", {"type": "ip"}),
        ("ip_range", {"type": "ip_range"}),
        ("none", {"type": "object", "enabled": False}),
        ("pt_model", {"type": "object", "properties": {}}),
        ("string_secret", {"type": "keyword", "doc_values": False, "index": False}),
        (
            "string",
            {
                "type": "text",
                "fields": {"keyword": {"ignore_above": 256, "type": "keyword"}},
            },
        ),
        ("url", {"ignore_above": 8191, "type": "keyword"}),
    ),
)
def test_default_mapping_values(field_name: str, expected: dict[str, Any]) -> None:
    """Every default mapping should preserve its existing Elasticsearch representation."""
    config = TestPtElasticConfigFactory.build_minimal()
    mapping = getattr(config, f"default_{field_name}_mapping")

    assert mapping == expected
    assert type(mapping) is MappingProxyType

    with pytest.raises(TypeError):
        mapping["type"] = "keyword"  # type: ignore[index]  # intentionally mutating read-only MappingProxyType to assert TypeError


@pytest.mark.parametrize(
    "field_name",
    tuple(name for name in PtElasticConfig.model_fields if name.endswith("_mapping")),
)
def test_configured_mapping_values_are_immutable(field_name: str) -> None:
    """Every configured mapping should copy and recursively freeze caller-owned dictionaries."""
    mutable_mapping: dict[str, Any] = {
        "type": "text",
        "fields": {"keyword": {"type": "keyword"}},
    }
    config = TestPtElasticConfigFactory.build_minimal(**{field_name: mutable_mapping})
    mapping = getattr(config, field_name)

    assert mapping == {"type": "text", "fields": {"keyword": {"type": "keyword"}}}
    assert type(mapping) is MappingProxyType
    assert type(mapping["fields"]) is MappingProxyType
    assert type(mapping["fields"]["keyword"]) is MappingProxyType

    with pytest.raises(TypeError):
        mapping["fields"]["keyword"]["type"] = "text"  # type: ignore[index]  # intentionally mutating read-only MappingProxyType to assert TypeError

    mutable_mapping["fields"]["keyword"]["type"] = "text"
    assert mapping["fields"]["keyword"]["type"] == "keyword"


def test_default_dict_mapping_is_none() -> None:
    """Dictionary mappings should require an explicit config or annotation by default."""
    config = TestPtElasticConfigFactory.build_minimal()

    assert config.default_dict_mapping is None


def test_pt_config_type_categories_match() -> None:
    """Output configs should expose the same alphabetically ordered type categories."""
    elastic_fields = tuple(PtElasticConfig.model_fields)
    typescript_fields = tuple(PtTypescriptConfig.model_fields)
    categories = (
        "any",
        "bool",
        "bytes",
        "callable",
        "complex",
        "custom_object",
        "date",
        "datetime",
        "decimal",
        "dict",
        "float",
        "fraction",
        "int",
        "ip",
        "ip_range",
        "none",
        "pt_model",
        "string",
        "string_secret",
        "url",
    )

    assert elastic_fields == tuple(
        sorted(
            (
                *(f"default_{category}_mapping" for category in categories),
                "default_pt_model_collection_type",
            )
        )
    )
    assert typescript_fields == tuple(
        sorted(
            (
                *(f"default_{category}_type" for category in categories),
                "default_pt_model_collection_type",
            )
        )
    )


def test_default_pt_model_collection_type() -> None:
    """Structured collections should default to nested Elasticsearch mappings."""
    config = TestPtElasticConfigFactory.build_minimal()

    assert config.default_pt_model_collection_type == "nested"


@pytest.mark.parametrize("collection_type", ("nested", "object"))
def test_pt_model_collection_type_accepts_supported_types(collection_type: str) -> None:
    """Structured collection mappings should accept the two supported object shapes."""
    config = TestPtElasticConfigFactory.build_minimal(
        default_pt_model_collection_type=collection_type
    )

    assert config.default_pt_model_collection_type == collection_type


@pytest.mark.parametrize("collection_type", ("flattened", "", None, 1))
def test_pt_model_collection_type_rejects_unsupported_types(
    collection_type: Any,
) -> None:
    """Structured collection settings should reject unsupported mapping types."""
    with pytest.raises(ValidationError, match="Input should be 'nested' or 'object'"):
        TestPtElasticConfigFactory.build_minimal(
            default_pt_model_collection_type=collection_type
        )


@pytest.mark.parametrize(
    ("field_name", "examples"),
    (
        (
            "default_bytes_mapping",
            [{"type": "keyword", "ignore_above": 8191}, {"type": "binary"}],
        ),
        (
            "default_decimal_mapping",
            [
                {"type": "keyword"},
                {"type": "scaled_float", "scaling_factor": 100.0},
                {"type": "double"},
            ],
        ),
        ("default_fraction_mapping", [{"type": "keyword"}, {"type": "double"}]),
        ("default_pt_model_collection_type", ["nested", "object"]),
        (
            "default_string_mapping",
            [
                {"type": "keyword"},
                {"type": "text"},
                {
                    "type": "text",
                    "fields": {"keyword": {"type": "keyword", "ignore_above": 256}},
                },
            ],
        ),
        (
            "default_url_mapping",
            [
                {"type": "keyword", "ignore_above": 8191},
                {
                    "type": "text",
                    "fields": {"keyword": {"type": "keyword", "ignore_above": 8191}},
                },
            ],
        ),
    ),
)
def test_pt_elastic_config_model_json_schema_examples(
    field_name: str, examples: list[Any]
) -> None:
    """Mapping schema examples should describe practical alternatives for configurable defaults."""
    assert (
        PtElasticConfig.model_json_schema()["properties"][field_name]["examples"]
        == examples
    )
