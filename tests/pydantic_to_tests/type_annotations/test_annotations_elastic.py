"""Tests for pydantic_to.type_annotations.annotations_elastic."""

from __future__ import annotations

import inspect
from collections.abc import Mapping
from types import MappingProxyType
from typing import Annotated, Any

import pytest

from pydantic_to.dtos.pt_config import PydanticToOutputType
from pydantic_to.type_annotations import (
    PydanticToElasticAnnotation,
    PydanticToElasticBigTextField,
    PydanticToElasticFlattenedDictField,
    PydanticToElasticNestedField,
    PydanticToElasticObjectField,
    PydanticToElasticSkipIndexedSearch,
    PydanticToElasticSkipSortAggScript,
)
from pydantic_to.type_annotations import annotations_elastic as annotations_elastic_mod


class _ConcreteElasticAnnotation(PydanticToElasticAnnotation):
    """Minimal concrete Elastic annotation for base-class default coverage."""

    python_type = None


_TEXT_WITH_KEYWORD: dict[str, Any] = {
    "type": "text",
    "fields": {"keyword": {"type": "keyword"}},
}


def test_pydantic_to_elastic_annotation_is_abstract() -> None:
    """PydanticToElasticAnnotation should stay abstract until python_type is set."""
    assert inspect.isabstract(PydanticToElasticAnnotation) is True
    assert inspect.isabstract(_ConcreteElasticAnnotation) is False
    assert _ConcreteElasticAnnotation.output_type is PydanticToOutputType.ELASTIC


def test_pydantic_to_elastic_annotation_get_dynamic_templates() -> None:
    """get_dynamic_templates should default to an empty tuple."""
    assert _ConcreteElasticAnnotation.get_dynamic_templates("scores", "scores") == ()


def test_pydantic_to_elastic_annotation_get_mapping() -> None:
    """get_mapping should default to None so normal conversion wins."""
    assert _ConcreteElasticAnnotation.get_mapping(Mapping[str, str]) is None


@pytest.mark.parametrize(
    ("mapping", "expected"),
    [
        ({"type": "keyword"}, {"type": "keyword"}),
        (
            MappingProxyType({"type": "keyword"}),
            {"type": "keyword"},
        ),
    ],
)
def test_pydantic_to_elastic_annotation_modify_mapping(
    mapping: Mapping[str, Any], expected: dict[str, Any]
) -> None:
    """modify_mapping should return a dict copy without changing keys."""
    assert _ConcreteElasticAnnotation.modify_mapping(str, mapping) == expected


def test_pydantic_to_elastic_big_text_field_get_annotations() -> None:
    """get_annotations should discover BigText on Annotated str fields."""
    type_hint = Annotated[str, PydanticToElasticBigTextField]

    assert PydanticToElasticAnnotation.get_annotations(type_hint) == (
        PydanticToElasticBigTextField,
    )
    assert PydanticToElasticBigTextField.__dict__["python_type"] is str


def test_pydantic_to_elastic_big_text_field_validate_type_hint() -> None:
    """validate_type_hint should require a str field for BigText."""
    assert PydanticToElasticBigTextField.validate_type_hint(str) is None

    with pytest.raises(
        TypeError,
        match=r"PydanticToElasticBigTextField requires a str field",
    ):
        PydanticToElasticBigTextField.validate_type_hint(int)


@pytest.mark.parametrize(
    ("mapping", "expected"),
    [
        (_TEXT_WITH_KEYWORD, {"type": "text"}),
        ({"type": "text"}, {"type": "text"}),
        ({"type": "keyword"}, {"type": "keyword"}),
        (
            MappingProxyType({"type": "keyword"}),
            {"type": "keyword"},
        ),
        (
            MappingProxyType(_TEXT_WITH_KEYWORD),
            {"type": "text"},
        ),
    ],
)
def test_pydantic_to_elastic_big_text_field_modify_mapping(
    mapping: Mapping[str, Any], expected: dict[str, Any]
) -> None:
    """modify_mapping should strip keyword multi-fields from text mappings only."""
    assert PydanticToElasticBigTextField.modify_mapping(str, mapping) == expected


@pytest.mark.parametrize(
    "annotation_cls",
    [
        PydanticToElasticFlattenedDictField,
        PydanticToElasticNestedField,
        PydanticToElasticObjectField,
    ],
)
def test_pydantic_to_elastic_dict_marker_validate_type_hint(
    annotation_cls: type[PydanticToElasticAnnotation],
) -> None:
    """Dict markers should require a Mapping field and reject scalars."""
    assert annotation_cls.__dict__["python_type"] is Mapping
    assert annotation_cls.validate_type_hint(Mapping[str, int]) is None
    assert annotation_cls.validate_type_hint(dict[str, int]) is None

    with pytest.raises(
        TypeError,
        match=rf"{annotation_cls.__name__} requires a Mapping field",
    ):
        annotation_cls.validate_type_hint(int)


def test_pydantic_to_elastic_flattened_dict_field_get_mapping() -> None:
    """get_mapping should return the flattened mapping."""
    assert PydanticToElasticFlattenedDictField.get_mapping(dict[str, int]) == {
        "type": "flattened"
    }


def test_pydantic_to_elastic_nested_field_get_mapping() -> None:
    """get_mapping should return the nested mapping."""
    assert PydanticToElasticNestedField.get_mapping(dict[str, int]) == {
        "type": "nested"
    }


def test_pydantic_to_elastic_object_field_get_mapping() -> None:
    """get_mapping should return the object mapping."""
    assert PydanticToElasticObjectField.get_mapping(dict[str, int]) == {
        "type": "object"
    }


def test_pydantic_to_elastic_skip_indexed_search_validate_type_hint() -> None:
    """SkipIndexedSearch should accept any field type."""
    assert PydanticToElasticSkipIndexedSearch.__dict__["python_type"] is None
    assert PydanticToElasticSkipIndexedSearch.validate_type_hint(int) is None
    assert PydanticToElasticSkipIndexedSearch.validate_type_hint(str) is None


def test_pydantic_to_elastic_skip_indexed_search_modify_mapping() -> None:
    """modify_mapping should set index false while preserving other keys."""
    assert PydanticToElasticSkipIndexedSearch.modify_mapping(
        str, _TEXT_WITH_KEYWORD
    ) == {
        **_TEXT_WITH_KEYWORD,
        "index": False,
    }
    assert PydanticToElasticSkipIndexedSearch.modify_mapping(
        int, MappingProxyType({"type": "long"})
    ) == {"type": "long", "index": False}


def test_pydantic_to_elastic_skip_sort_agg_script_validate_type_hint() -> None:
    """SkipSortAggScript should accept any field type."""
    assert PydanticToElasticSkipSortAggScript.__dict__["python_type"] is None
    assert PydanticToElasticSkipSortAggScript.validate_type_hint(float) is None


@pytest.mark.parametrize(
    ("mapping", "expected"),
    [
        (
            {"type": "keyword"},
            {"type": "keyword", "doc_values": False},
        ),
        (
            MappingProxyType({"type": "keyword", "ignore_above": 256}),
            {"type": "keyword", "ignore_above": 256, "doc_values": False},
        ),
        (
            _TEXT_WITH_KEYWORD,
            {
                "type": "text",
                "fields": {"keyword": {"type": "keyword", "doc_values": False}},
            },
        ),
        (
            {"type": "text"},
            {"type": "text"},
        ),
        (
            MappingProxyType({"type": "text"}),
            {"type": "text"},
        ),
        (
            {"type": "text", "fields": "not-a-mapping"},
            {"type": "text", "fields": "not-a-mapping"},
        ),
        (
            {"type": "text", "fields": {"keyword": "not-a-mapping"}},
            {"type": "text", "fields": {"keyword": "not-a-mapping"}},
        ),
        (
            {"type": "text", "fields": {"keyword": {"type": "text"}}},
            {"type": "text", "fields": {"keyword": {"type": "text"}}},
        ),
        (
            {
                "type": "text",
                "fields": {
                    "raw": {"type": "keyword"},
                    "keyword": {"type": "keyword", "ignore_above": 256},
                },
            },
            {
                "type": "text",
                "fields": {
                    "raw": {"type": "keyword"},
                    "keyword": {
                        "type": "keyword",
                        "ignore_above": 256,
                        "doc_values": False,
                    },
                },
            },
        ),
    ],
)
def test_pydantic_to_elastic_skip_sort_agg_script_modify_mapping(
    mapping: Mapping[str, Any], expected: dict[str, Any]
) -> None:
    """modify_mapping should disable doc_values on keyword mappings and multi-fields."""
    assert PydanticToElasticSkipSortAggScript.modify_mapping(str, mapping) == expected


def test_annotations_elastic_module_exports() -> None:
    """Public annotation classes should remain exported from the package module."""
    assert (
        annotations_elastic_mod.PydanticToElasticAnnotation
        is PydanticToElasticAnnotation
    )
    assert (
        annotations_elastic_mod.PydanticToElasticBigTextField
        is PydanticToElasticBigTextField
    )
    assert (
        annotations_elastic_mod.PydanticToElasticFlattenedDictField
        is PydanticToElasticFlattenedDictField
    )
    assert (
        annotations_elastic_mod.PydanticToElasticNestedField
        is PydanticToElasticNestedField
    )
    assert (
        annotations_elastic_mod.PydanticToElasticObjectField
        is PydanticToElasticObjectField
    )
    assert (
        annotations_elastic_mod.PydanticToElasticSkipIndexedSearch
        is PydanticToElasticSkipIndexedSearch
    )
    assert (
        annotations_elastic_mod.PydanticToElasticSkipSortAggScript
        is PydanticToElasticSkipSortAggScript
    )
