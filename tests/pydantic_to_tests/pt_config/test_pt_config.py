"""Tests for pydantic_to.pt_config.pt_config."""

from __future__ import annotations

from pydantic_to import PtFileConfig, PtOutputType, pt_config
from pydantic_to_fixtures.pydantic_to_fixture_factories import TestPtFileConfigFactory


def test_pt_file_config_model_json_schema() -> None:
    """model_json_schema should attach top-level examples and models schema metadata."""
    schema = PtFileConfig.model_json_schema()

    assert schema["examples"] == [
        {
            "file_name": "company",
            "models": ["Company"],
        },
        {
            "file_name": "api_extra_fields",
            "models": ["ApiExtraFields"],
            "constants_config": {"line_length": 80},
        },
        {
            "file_name": "user",
            "models": ["User"],
            "constants_config": {"line_length": 80},
        },
    ]
    assert schema["properties"]["models"]["type"] == "array"
    assert schema["properties"]["models"]["minItems"] == 1


def test_pt_file_config_defaults() -> None:
    """TestPtFileConfigFactory should build a valid PtFileConfig with default sub-configs."""
    config = TestPtFileConfigFactory.build(file_name="example")

    assert config.file_name == "example"
    assert config.constants_config.line_length == 88
    assert config.fields_config.skip_non_model_fields is True


def test_pt_file_config_default_typescript_config() -> None:
    """Default factories should create independent TypeScript configs for each file."""
    first_config = TestPtFileConfigFactory.build_omitting_namespaces()
    second_config = TestPtFileConfigFactory.build_omitting_namespaces()

    assert first_config.typescript_config.default_string_type == "string"
    assert first_config.typescript_config is not second_config.typescript_config
    assert (
        PtFileConfig.model_json_schema()["properties"]["typescript_config"]["$ref"]
        == "#/$defs/PtTypescriptConfig"
    )


def test_pt_file_config_default_style_config() -> None:
    """Each file receives an independent style config with stable, unsorted defaults."""
    first_config = TestPtFileConfigFactory.build_omitting_namespaces()
    second_config = TestPtFileConfigFactory.build_omitting_namespaces()

    assert first_config.style_config.model_dump() == {
        "json_indent": 4,
        "sort_keys": False,
        "write_generated_timestamps": False,
    }
    assert first_config.style_config is not second_config.style_config


def test_pt_file_config_default_schemas_config() -> None:
    """Each file receives an independent schema configuration with a public schema."""
    first_config = TestPtFileConfigFactory.build_omitting_namespaces()
    second_config = TestPtFileConfigFactory.build_omitting_namespaces()

    assert first_config.schemas_config is not second_config.schemas_config
    assert (
        PtFileConfig.model_json_schema()["properties"]["schemas_config"]["$ref"]
        == "#/$defs/PtSchemasConfig"
    )


def test_pt_output_type_values() -> None:
    """Output formats retain stable values through the root and pt_config exports."""
    assert tuple(output_type.value for output_type in PtOutputType) == (
        "elastic",
        "pyarrow",
        "typescript",
    )
    assert PtOutputType is pt_config.PtOutputType
    assert PtOutputType.__module__ == "pydantic_to.pt_config.pt_config"


def test_pt_file_config_default_pyarrow_config() -> None:
    """Each file receives an independent PyArrow config with a public schema."""
    first_config = TestPtFileConfigFactory.build_omitting_namespaces()
    second_config = TestPtFileConfigFactory.build_omitting_namespaces()

    assert first_config.pyarrow_config.default_int_type == "pa.int64()"
    assert first_config.pyarrow_config is not second_config.pyarrow_config
    assert (
        PtFileConfig.model_json_schema()["properties"]["pyarrow_config"]["$ref"]
        == "#/$defs/PtPyArrowConfig"
    )
