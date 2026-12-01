"""Tests for ConstantsFileGeneratorTypescript."""

from __future__ import annotations

import pytest

from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    PtExampleModel,
    PtExampleStatusEnum,
    TestConstantsFileGeneratorTypescriptFactory,
    TestPydanticModelTraverserFactory,
    TestPydanticToFileConfigFactory,
)


def test_generate_constants_content() -> None:
    """generate_constants_content should flatten nested fields and apply supplements."""

    def _user_constants_name_transform_override_func(
        field_path: str, transformed_value: str
    ) -> str:
        if field_path.startswith("user_"):
            transformed_value = transformed_value.replace("USER_", "")
            transformed_value = transformed_value.replace("_DATA__", "__")
        return transformed_value

    def _percentile_supplement_func(
        field_name: str, _type_hint: object
    ) -> dict[str, dict[str, str]] | None:
        if field_name != "value":
            return None
        return {f"{field_name}_percentile": {"type": "float"}}

    config = TestPydanticToFileConfigFactory.build_traversal_example(
        file_name="user",
    )
    config = TestPydanticToFileConfigFactory.build(
        file_name="user",
        models=config.models,
        constants_line_length=80,
        constants_name_transform_override_func=(
            _user_constants_name_transform_override_func
        ),
        field_supplement_func=_percentile_supplement_func,
    )

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestConstantsFileGeneratorTypescriptFactory.yield_fixture_unpatched() as (
        constants
    ):
        content = constants.generate_constants_content(config, traversed_fields)

    assert "export const USER_CONSTANTS = {" in content
    assert "  COUNT: 'count'," in content
    assert "  NESTED__FLAG: 'nested.flag'," in content
    assert "  TAGS: 'tags'," in content
    assert "  VALUE: 'value'," in content
    assert "  VALUE_PERCENTILE: 'value_percentile'," in content


def test_generate_constants_content_enum_only() -> None:
    """generate_constants_content should emit Enum members and skip protected names."""
    config = TestPydanticToFileConfigFactory.build(
        file_name="example_status",
        models=(PtExampleStatusEnum,),
        write_schemas=False,
    )

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestConstantsFileGeneratorTypescriptFactory.yield_fixture_unpatched() as (
        constants
    ):
        content = constants.generate_constants_content(config, traversed_fields)

    assert "export const EXAMPLE_STATUS = {" in content
    assert "  ACTIVE: 'active'," in content
    assert "  CLOSED: 'closed'," in content
    assert "_INTERNAL" not in content


def test_generate_constants_content_mixed_enum_and_model() -> None:
    """generate_constants_content should allow Enum and BaseModel entries in one config."""
    config = TestPydanticToFileConfigFactory.build(
        file_name="mixed_example",
        models=(PtExampleStatusEnum, PtExampleModel),
    )

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestConstantsFileGeneratorTypescriptFactory.yield_fixture_unpatched() as (
        constants
    ):
        content = constants.generate_constants_content(config, traversed_fields)

    assert "export const MIXED_EXAMPLE_CONSTANTS = {" in content
    assert "  ACTIVE: 'active'," in content
    assert "  CLOSED: 'closed'," in content
    assert "  VALUE: 'value'," in content
    assert "_INTERNAL" not in content


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_generate_constants_content_supported_registry(
    case: PtSupportedTypeCase,
) -> None:
    """generate_constants_content should emit a path constant for each registry field."""
    config = TestPydanticToFileConfigFactory.build_supported_types_example()

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestConstantsFileGeneratorTypescriptFactory.yield_fixture_unpatched() as (
        constants
    ):
        content = constants.generate_constants_content(config, traversed_fields)

    assert "export const SUPPORTED_TYPES_CONSTANTS = {" in content
    assert f"  {case.constants_name}: '{case.field_name}'," in content


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_generate_constants_content_supported_dataclass_registry(
    case: PtSupportedTypeCase,
) -> None:
    """generate_constants_content should emit a path constant for each dataclass field."""
    config = TestPydanticToFileConfigFactory.build_supported_dataclass_types_example()

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestConstantsFileGeneratorTypescriptFactory.yield_fixture_unpatched() as (
        constants
    ):
        content = constants.generate_constants_content(config, traversed_fields)

    assert "export const SUPPORTED_DATACLASS_TYPES_CONSTANTS = {" in content
    assert f"  {case.constants_name}: '{case.field_name}'," in content
