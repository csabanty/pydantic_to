"""Tests for pydantic_to.pt_config.pt_config_constants."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtConstantsConfigFactory,
    TestPtConstantsNameTransformInputFactory,
    TestPtConstantsOutputFileNameInputFactory,
)


def test_name_transform_func() -> None:
    """name_transform_func should uppercase and sanitize paths by default."""
    config = TestPtConstantsConfigFactory.build()

    assert config.name_transform_func("user.username") == "USER__USERNAME"
    assert (
        config.name_transform_func("company.employees.full_name")
        == "COMPANY__EMPLOYEES__FULL_NAME"
    )
    assert config.name_transform_func("metrics[0].value") == "METRICS_0___VALUE"


def test_name_transform_func_with_override() -> None:
    """name_transform_func should apply custom overrides from build_with_custom_overrides."""
    config = TestPtConstantsConfigFactory.build_with_custom_overrides()

    assert (
        config.line_length == TestPtConstantsConfigFactory.CUSTOM_OVERRIDE_LINE_LENGTH
    )
    assert (
        config.name_transform_func("user_profile_data.user_email") == "PROFILE__EMAIL"
    )
    assert (
        config.name_transform_func("company.employees.full_name")
        == "COMPANY__EMPLOYEES__FULL_NAME"
    )


@pytest.mark.parametrize(
    ("output_type", "extension", "expected"),
    (
        ("elastic", ".py", "elastic_constants_company.py"),
        ("pyarrow", ".py", "pyarrow_constants_company.py"),
        ("typescript", ".ts", "typescript_constants_company.ts"),
    ),
)
def test_default_output_file_name(
    output_type: str, extension: str, expected: str
) -> None:
    """Constants filename defaults retain the format prefix and supplied extension."""
    config = TestPtConstantsConfigFactory.build_minimal()
    context = TestPtConstantsOutputFileNameInputFactory.build(
        file_name="company", output_file_extension=extension, output_type=output_type
    )

    assert config.output_file_name_func(context) == expected
    assert (
        config.model_json_schema()["properties"]["output_file_name_func"]["type"]
        == "string"
    )


def test_output_file_name_input_validation() -> None:
    """Filename callback inputs preserve explicit values and reject invalid changes."""
    values = {
        "file_name": "company",
        "output_file_extension": ".ts",
        "output_type": "typescript",
    }
    context = TestPtConstantsOutputFileNameInputFactory.build(
        file_name="company", output_file_extension=".ts", output_type="typescript"
    )

    assert context.model_dump() == values
    with pytest.raises(ValidationError, match="Instance is frozen"):
        context.file_name = "replacement"

    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        TestPtConstantsOutputFileNameInputFactory.build(
            file_name="company",
            output_file_extension=".ts",
            output_type="typescript",
            unknown_context="unsupported",
        )

    with pytest.raises(ValidationError, match="Input should be a valid string"):
        TestPtConstantsOutputFileNameInputFactory.build(file_name=123)

    assert {
        name: field.examples for name, field in type(context).model_fields.items()
    } == {
        "file_name": ["company", "user", "api_extra_fields"],
        "output_file_extension": [".py", ".ts"],
        "output_type": ["elastic", "pyarrow", "typescript"],
    }
    assert all(field.description for field in type(context).model_fields.values())


def test_name_transform_input_validation() -> None:
    """Naming callbacks receive the original field path and normalized name."""
    values = {"raw_value": "user.username", "transformed_value": "USER__USERNAME"}
    context = TestPtConstantsNameTransformInputFactory.build(
        raw_value="user.username", transformed_value="USER__USERNAME"
    )

    assert context.model_dump() == values
    with pytest.raises(ValidationError, match="Instance is frozen"):
        context.raw_value = "replacement"

    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        TestPtConstantsNameTransformInputFactory.build(
            raw_value="user.username",
            transformed_value="USER__USERNAME",
            field_path="legacy",
        )

    assert {
        name: field.examples for name, field in type(context).model_fields.items()
    } == {
        "raw_value": [
            "user.username",
            "company.employees.full_name",
            "metrics[0].value",
        ],
        "transformed_value": [
            "USER__USERNAME",
            "COMPANY__EMPLOYEES__FULL_NAME",
            "METRICS_0___VALUE",
        ],
    }
    assert all(field.description for field in type(context).model_fields.values())
