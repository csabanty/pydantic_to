"""Tests for pydantic_to.dtos.pt_config_elastic."""

from __future__ import annotations

from types import MappingProxyType

import pytest

from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPydanticToElasticConfigFactory,
)


def test_default_mappings_are_immutable() -> None:
    """Default elastic mapping trees should be deep-frozen MappingProxyType values."""
    mutable_string_mapping = {
        "fields": {"keyword": {"type": "keyword"}},
        "type": "text",
    }
    config = TestPydanticToElasticConfigFactory.build(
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
        config.default_string_mapping["type"] = "keyword"  # type: ignore[index]

    with pytest.raises(TypeError):
        config.default_string_mapping["fields"]["keyword"] = {"type": "text"}  # type: ignore[index]

    # Caller-owned input dicts remain mutable; only the stored config values are frozen.
    mutable_string_mapping["type"] = "keyword"
    assert config.default_string_mapping["type"] == "text"
