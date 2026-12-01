"""Tests for pydantic_to.type_converters.type_converter_elastic.TypeConverterElastic."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal
from typing import Annotated, Any

import pytest

from pydantic_to.type_annotations import (
    PydanticToElasticBigTextField,
    PydanticToElasticFlattenedDictField,
    PydanticToElasticNestedField,
    PydanticToElasticObjectField,
    PydanticToElasticSkipIndexedSearch,
    PydanticToElasticSkipSortAggScript,
)
from pydantic_to_fixtures.pt_supported_type_cases import (
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    PT_SUPPORTED_TYPE_CASES,
    PtSupportedTypeCase,
)
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    PtCustomElasticMapAnnotation,
    PtNestedExampleDataclass,
    PtNestedExampleModel,
    TestPydanticToElasticConfigFactory,
    TestPydanticToFileConfigFactory,
    TestTypeConverterElasticFactory,
)

_TEXT_WITH_KEYWORD: dict[str, Any] = {
    "type": "text",
    "fields": {"keyword": {"type": "keyword"}},
}


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        (Any, {"type": "object", "enabled": False}),
        (
            Annotated[Mapping[str, float], PydanticToElasticFlattenedDictField],
            {"type": "flattened"},
        ),
        (
            Annotated[Mapping[str, float], PydanticToElasticNestedField],
            {"type": "nested"},
        ),
        (
            Annotated[Mapping[str, float], PydanticToElasticObjectField],
            {"type": "object"},
        ),
        (
            Annotated[Mapping[str, str], PtCustomElasticMapAnnotation],
            {"dynamic": "strict", "type": "object"},
        ),
        (
            Annotated[str, PydanticToElasticBigTextField],
            {"type": "text"},
        ),
        (
            Annotated[
                str,
                PydanticToElasticBigTextField,
                PydanticToElasticSkipIndexedSearch,
                PydanticToElasticSkipSortAggScript,
            ],
            {"type": "text", "index": False},
        ),
        (
            Annotated[str, PydanticToElasticSkipIndexedSearch],
            {**_TEXT_WITH_KEYWORD, "index": False},
        ),
        (
            Annotated[str, PydanticToElasticSkipSortAggScript],
            {
                "type": "text",
                "fields": {"keyword": {"type": "keyword", "doc_values": False}},
            },
        ),
        (Decimal, _TEXT_WITH_KEYWORD),
        (PtNestedExampleDataclass, {"type": "object", "properties": {}}),
        (PtNestedExampleModel, {"type": "object", "properties": {}}),
        (bool, {"type": "boolean"}),
        (float, {"type": "double"}),
        (int, {"type": "long"}),
        (list[PtNestedExampleDataclass], {"type": "nested", "properties": {}}),
        (list[PtNestedExampleModel], {"type": "nested", "properties": {}}),
        (list[int], {"type": "long"}),
        (list[str], _TEXT_WITH_KEYWORD),
        (str, _TEXT_WITH_KEYWORD),
    ],
)
def test_convert_type_hint(type_hint: object, expected: dict[str, Any]) -> None:
    """convert_type_hint should apply markers and map scalars, Any, and lists."""
    config = TestPydanticToFileConfigFactory.build()

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        (Decimal, {"scaling_factor": 1000.0, "type": "scaled_float"}),
        (float, {"scaling_factor": 100.0, "type": "scaled_float"}),
        (str, {"type": "keyword"}),
    ],
)
def test_convert_type_hint_configured_defaults(
    type_hint: object, expected: dict[str, Any]
) -> None:
    """convert_type_hint should honor configured scalar mapping defaults."""
    config = TestPydanticToFileConfigFactory.build(
        elastic_config=TestPydanticToElasticConfigFactory.build_scaled_float(),
    )

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(type_hint, config) == expected


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_TYPE_CASES],
)
def test_convert_type_hint_supported_registry(case: PtSupportedTypeCase) -> None:
    """convert_type_hint should emit each registry elastic_mapping."""
    config = TestPydanticToFileConfigFactory.build_supported_types_example()

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(case.python_type, config) == dict(
            case.elastic_mapping
        )


@pytest.mark.parametrize(
    "case",
    PT_SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in PT_SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_convert_type_hint_supported_dataclass_registry(
    case: PtSupportedTypeCase,
) -> None:
    """convert_type_hint should emit each dataclass-registry elastic_mapping."""
    config = TestPydanticToFileConfigFactory.build_supported_dataclass_types_example()

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(case.python_type, config) == dict(
            case.elastic_mapping
        )


def test_convert_type_hint_unmarked_dict() -> None:
    """convert_type_hint should reject unmarked dict/Mapping fields."""
    config = TestPydanticToFileConfigFactory.build()

    with (
        TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter,
        pytest.raises(
            ValueError,
            match=(
                r"type_hint=dict\[str, float\].*"
                r"PydanticToElasticFlattenedDictField"
            ),
        ),
    ):
        converter.convert_type_hint(dict[str, float], config)


def test_convert_type_hint_annotation_python_type_mismatch() -> None:
    """convert_type_hint should reject annotations applied to incompatible fields."""
    config = TestPydanticToFileConfigFactory.build()

    with (
        TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter,
        pytest.raises(
            TypeError,
            match=(
                r"PydanticToElasticFlattenedDictField requires a Mapping field, "
                r"got type_hint=typing.Annotated\[int"
            ),
        ),
    ):
        converter.convert_type_hint(
            Annotated[int, PydanticToElasticFlattenedDictField], config
        )


def test_convert_type_hint_nested_model() -> None:
    """convert_type_hint should return an object shell with an empty properties bag."""
    config = TestPydanticToFileConfigFactory.build_traversal_example()

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(PtNestedExampleModel, config) == {
            "type": "object",
            "properties": {},
        }


def test_convert_type_hint_list_of_model() -> None:
    """convert_type_hint should map list[Model] as nested with an empty properties bag."""
    config = TestPydanticToFileConfigFactory.build_traversal_example()

    with TestTypeConverterElasticFactory.yield_fixture_unpatched() as converter:
        assert converter.convert_type_hint(list[PtNestedExampleModel], config) == {
            "type": "nested",
            "properties": {},
        }
