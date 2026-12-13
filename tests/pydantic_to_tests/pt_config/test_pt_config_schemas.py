"""Tests for public schema generation configuration."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestPtSchemasConfigFactory,
    TestPtSchemasOutputFileNameInputFactory,
)


@pytest.mark.parametrize(
    ("output_type", "extension", "expected"),
    (
        ("elastic", ".py", "elastic_schemas_company.py"),
        ("pyarrow", ".py", "pyarrow_schemas_company.py"),
        ("typescript", ".ts", "typescript_schemas_company.ts"),
    ),
)
def test_default_output_file_name(
    output_type: str, extension: str, expected: str
) -> None:
    """Schema filename defaults retain the format prefix and supplied extension."""
    config = TestPtSchemasConfigFactory.build_minimal()
    context = TestPtSchemasOutputFileNameInputFactory.build(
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
    context = TestPtSchemasOutputFileNameInputFactory.build(
        file_name="company", output_file_extension=".ts", output_type="typescript"
    )

    assert context.model_dump() == values
    with pytest.raises(ValidationError, match="Instance is frozen"):
        context.file_name = "replacement"

    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        TestPtSchemasOutputFileNameInputFactory.build(
            file_name="company",
            output_file_extension=".ts",
            output_type="typescript",
            unknown_context="unsupported",
        )

    with pytest.raises(ValidationError, match="Input should be a valid string"):
        TestPtSchemasOutputFileNameInputFactory.build(file_name=123)

    assert {
        name: field.examples for name, field in type(context).model_fields.items()
    } == {
        "file_name": ["company", "user", "api_extra_fields"],
        "output_file_extension": [".py", ".ts"],
        "output_type": ["elastic", "pyarrow", "typescript"],
    }
    assert all(field.description for field in type(context).model_fields.values())
