"""Tests for pydantic_to.pt_config.pt_config_typescript."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from pydantic_to.pt_config import PtTypescriptConfig
from pydantic_to.pt_config.pt_config_typescript import (
    PtTypescriptConfig as ModulePtTypescriptConfig,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtTypescriptConfigFactory,
)


def test_pt_typescript_config_defaults() -> None:
    """Default TypeScript scalar types should preserve the existing JSON representations."""
    config = TestPtTypescriptConfigFactory.build_minimal()

    assert config.model_dump() == {
        "default_any_type": "unknown",
        "default_bool_type": "boolean",
        "default_bytes_type": "string",
        "default_callable_type": "unknown",
        "default_complex_type": "string",
        "default_custom_object_type": "unknown",
        "default_date_type": "string",
        "default_datetime_type": "string",
        "default_decimal_type": "string",
        "default_dict_type": None,
        "default_float_type": "number",
        "default_fraction_type": "string",
        "default_int_type": "number",
        "default_ip_type": "string",
        "default_ip_range_type": "string",
        "default_none_type": "null",
        "default_pt_model_collection_type": "Array",
        "default_pt_model_type": None,
        "default_string_type": "string",
        "default_string_secret_type": "string",
        "default_url_type": "string",
    }


def test_pt_typescript_config_model_json_schema() -> None:
    """model_json_schema should describe each configurable TypeScript scalar type."""
    config = TestPtTypescriptConfigFactory.build_minimal()
    schema = PtTypescriptConfig.model_json_schema()

    assert tuple(schema["properties"]) == tuple(PtTypescriptConfig.model_fields)
    for name, default_type in config.model_dump().items():
        assert schema["properties"][name]["default"] == default_type
        if default_type is None:
            assert schema["properties"][name]["anyOf"] == [
                {"minLength": 1, "type": "string"},
                {"type": "null"},
            ]
        else:
            assert schema["properties"][name]["type"] == "string"


def test_pt_typescript_config_is_frozen() -> None:
    """TypeScript config values should reject mutation after construction."""
    config = TestPtTypescriptConfigFactory.build_minimal()

    with pytest.raises(ValidationError, match="Instance is frozen"):
        config.default_string_type = "CustomString"


def test_pt_typescript_config_rejects_unknown_fields() -> None:
    """TypeScript config should reject misspelled customization options."""
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        TestPtTypescriptConfigFactory.build_minimal(default_str_type="CustomString")


@pytest.mark.parametrize(
    "field_name",
    tuple(
        name
        for name in PtTypescriptConfig.model_fields
        if name != "default_pt_model_collection_type"
    ),
)
def test_pt_typescript_config_rejects_empty_types(field_name: str) -> None:
    """Every scalar type override should require a nonempty TypeScript type."""
    with pytest.raises(
        ValidationError, match="String should have at least 1 character"
    ):
        TestPtTypescriptConfigFactory.build_minimal(**{field_name: ""})


@pytest.mark.parametrize(
    "field_name",
    tuple(
        name
        for name in PtTypescriptConfig.model_fields
        if name != "default_pt_model_collection_type"
    ),
)
@pytest.mark.parametrize("typescript_type", ("A", "AB"))
def test_pt_typescript_config_accepts_nonempty_types(
    field_name: str, typescript_type: str
) -> None:
    """Scalar type overrides should accept strings at and above the minimum length."""
    config = TestPtTypescriptConfigFactory.build_minimal(
        **{field_name: typescript_type}
    )

    assert getattr(config, field_name) == typescript_type


@pytest.mark.parametrize(
    "field_name",
    tuple(
        name
        for name in PtTypescriptConfig.model_fields
        if name != "default_pt_model_collection_type"
    ),
)
@pytest.mark.parametrize("invalid_type", (1, False))
def test_pt_typescript_config_rejects_non_string_types(
    field_name: str, invalid_type: int | bool
) -> None:
    """Scalar type overrides should reject non-string values without coercion."""
    with pytest.raises(ValidationError, match="Input should be a valid string"):
        TestPtTypescriptConfigFactory.build_minimal(**{field_name: invalid_type})


def test_pt_typescript_config_package_export() -> None:
    """PtTypescriptConfig should remain available from the public package root."""
    assert PtTypescriptConfig is ModulePtTypescriptConfig


@pytest.mark.parametrize("field_name", ("default_dict_type", "default_pt_model_type"))
def test_pt_typescript_config_accepts_nullable_types(field_name: str) -> None:
    """Container and structured defaults should allow None to preserve inferred types."""
    config = TestPtTypescriptConfigFactory.build_minimal(**{field_name: None})

    assert getattr(config, field_name) is None


@pytest.mark.parametrize(
    "field_name",
    tuple(
        name
        for name in PtTypescriptConfig.model_fields
        if name
        not in (
            "default_dict_type",
            "default_pt_model_type",
            "default_pt_model_collection_type",
        )
    ),
)
def test_pt_typescript_config_rejects_null_scalar_types(field_name: str) -> None:
    """Scalar defaults should reject None instead of silently changing conversion behavior."""
    with pytest.raises(ValidationError, match="Input should be a valid string"):
        TestPtTypescriptConfigFactory.build_minimal(**{field_name: None})


@pytest.mark.parametrize(
    ("field_name", "examples"),
    (
        ("default_bytes_type", ["string", "ReadonlyArray<number>", "Uint8Array"]),
        ("default_date_type", ["string", "Date"]),
        ("default_decimal_type", ["string", "number"]),
        ("default_dict_type", [None, "Readonly<Record<string, unknown>>"]),
        ("default_fraction_type", ["string", "number"]),
        ("default_pt_model_collection_type", ["Array", "ReadonlyArray"]),
        ("default_pt_model_type", [None, "Readonly<Record<string, unknown>>"]),
        ("default_url_type", ["string", "URL"]),
    ),
)
def test_pt_typescript_config_model_json_schema_examples(
    field_name: str, examples: list[str | None]
) -> None:
    """TypeScript schema examples should describe common scalar and container alternatives."""
    assert (
        PtTypescriptConfig.model_json_schema()["properties"][field_name]["examples"]
        == examples
    )


@pytest.mark.parametrize("collection_type", ("Array", "ReadonlyArray"))
def test_pt_model_collection_type_accepts_supported_types(collection_type: str) -> None:
    """Structured collection settings should accept mutable and readonly TypeScript arrays."""
    config = TestPtTypescriptConfigFactory.build_minimal(
        default_pt_model_collection_type=collection_type
    )

    assert config.default_pt_model_collection_type == collection_type


@pytest.mark.parametrize(
    "collection_type", ("array", "readonlyarray", "object", "", None, 1, False)
)
def test_pt_model_collection_type_rejects_unsupported_types(
    collection_type: object,
) -> None:
    """Structured collection settings should reject unsupported and non-string values."""
    with pytest.raises(
        ValidationError, match="Input should be 'Array' or 'ReadonlyArray'"
    ):
        TestPtTypescriptConfigFactory.build_minimal(
            default_pt_model_collection_type=collection_type
        )


def test_pt_model_collection_type_model_json_schema() -> None:
    """The collection setting schema should expose its exact default and supported alternatives."""
    assert PtTypescriptConfig.model_json_schema()["properties"][
        "default_pt_model_collection_type"
    ] == {
        "default": "Array",
        "description": "TypeScript collection type for Pydantic models, dataclasses, and TypedDicts. Array preserves ElementType[] output; ReadonlyArray prevents adding or replacing elements.",
        "enum": ["Array", "ReadonlyArray"],
        "examples": ["Array", "ReadonlyArray"],
        "title": "Default Pt Model Collection Type",
        "type": "string",
    }
