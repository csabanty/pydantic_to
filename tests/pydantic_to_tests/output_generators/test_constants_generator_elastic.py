"""Tests for ConstantsFileGeneratorElastic."""

from __future__ import annotations

import pytest

from pydantic_to.dtos.internal_dtos import PtType
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestConstantsFileGeneratorElasticFactory,
    TestPtTraversedFieldFactory,
    TestPydanticModelTraverserFactory,
    TestPydanticToFileConfigFactory,
)


def test_generate_constants_content() -> None:
    """generate_constants_content should emit leaf paths from traversed fields."""

    def _user_constants_name_transform_override_func(
        field_path: str, transformed_value: str
    ) -> str:
        if field_path.startswith("user_"):
            transformed_value = transformed_value.replace("USER_", "")
            transformed_value = transformed_value.replace("_DATA__", "__")
        return transformed_value

    config = TestPydanticToFileConfigFactory.build(
        file_name="user",
        constants_name_transform_override_func=(
            _user_constants_name_transform_override_func
        ),
    )
    traversed_fields = (
        TestPtTraversedFieldFactory.build(
            field_name="id",
            field_path="id",
            model_name="User",
            pt_type=PtType.INT,
            type_hint=int,
        ),
        TestPtTraversedFieldFactory.build(
            field_name="addresses",
            field_path="addresses",
            model_name="User",
            nested_model_name="UserAddress",
            pt_type=PtType.LIST,
            type_hint=list,
        ),
        TestPtTraversedFieldFactory.build(
            field_name="street",
            field_path="addresses.street",
            model_name="UserAddress",
            pt_type=PtType.STR,
            type_hint=str,
        ),
        TestPtTraversedFieldFactory.build(
            field_name="user_profile_data",
            field_path="user_profile_data",
            model_name="User",
            nested_model_name="UserProfile",
            pt_type=PtType.PYDANTIC_MODEL,
            type_hint=object,
        ),
        TestPtTraversedFieldFactory.build(
            field_name="user_email",
            field_path="user_profile_data.user_email",
            model_name="UserProfile",
            pt_type=PtType.STR,
            type_hint=str,
        ),
    )

    with TestConstantsFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        constants
    ):
        content = constants.generate_constants_content(config, traversed_fields)

    assert "class USER_CONSTANTS:" in content
    assert '    ID = "id"' in content
    assert '    ADDRESSES__STREET = "addresses.street"' in content
    assert '    PROFILE__EMAIL = "user_profile_data.user_email"' in content
    assert "ADDRESSES =" not in content
    assert "USER_PROFILE_DATA =" not in content


def test_generate_constants_content_field_supplement() -> None:
    """generate_constants_content should emit field_supplement_func sibling paths."""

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
        field_supplement_func=_percentile_supplement_func,
    )

    with TestPydanticModelTraverserFactory.yield_fixture_unpatched() as traverser:
        traversed_fields = tuple(traverser.iter_traversed_fields(config))

    with TestConstantsFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        constants
    ):
        content = constants.generate_constants_content(config, traversed_fields)

    assert "class USER_CONSTANTS:" in content
    assert '    COUNT = "count"' in content
    assert '    NESTED__FLAG = "nested.flag"' in content
    assert '    TAGS = "tags"' in content
    assert '    VALUE = "value"' in content
    assert '    VALUE_PERCENTILE = "value_percentile"' in content
    assert "NESTED =" not in content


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

    with TestConstantsFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        constants
    ):
        content = constants.generate_constants_content(config, traversed_fields)

    assert "class SUPPORTED_TYPES_CONSTANTS:" in content
    assert f'    {case.constants_name} = "{case.field_name}"' in content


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

    with TestConstantsFileGeneratorElasticFactory.yield_fixture_unpatched() as (
        constants
    ):
        content = constants.generate_constants_content(config, traversed_fields)

    assert "class SUPPORTED_DATACLASS_TYPES_CONSTANTS:" in content
    assert f'    {case.constants_name} = "{case.field_name}"' in content
