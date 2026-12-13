"""Tests for pydantic_to.pt_custom_annotations.annotations_elastic."""

from __future__ import annotations

import inspect
from collections.abc import Mapping
from types import MappingProxyType
from typing import Annotated, Any

import pytest

from pydantic_to.pt_config.pt_config import PtOutputType
from pydantic_to.pt_custom_annotations import (
    PtCustomElasticAnnotation,
    PtElasticDisableDocValuesField,
    PtElasticFlattenedDictField,
    PtElasticKeywordField,
    PtElasticNestedField,
    PtElasticObjectField,
    PtElasticSkipIndexingField,
    PtElasticTextAndKeywordField,
    PtElasticTextField,
)
from pydantic_to.pt_custom_annotations import (
    annotations_elastic as annotations_elastic_mod,
)


class _ConcreteElasticAnnotation(PtCustomElasticAnnotation):
    """Minimal concrete Elastic annotation for base-class default coverage."""

    python_type = None


_TEXT_WITH_KEYWORD: dict[str, Any] = {
    "type": "text",
    "fields": {"keyword": {"type": "keyword"}},
}


def test_pt_custom_elastic_annotation_is_abstract() -> None:
    """PtCustomElasticAnnotation should stay abstract until python_type is set."""
    assert inspect.isabstract(PtCustomElasticAnnotation) is True
    assert inspect.isabstract(_ConcreteElasticAnnotation) is False
    assert _ConcreteElasticAnnotation.output_type is PtOutputType.ELASTIC


def test_pt_custom_elastic_annotation_get_dynamic_templates() -> None:
    """get_dynamic_templates should default to an empty tuple."""
    assert _ConcreteElasticAnnotation.get_dynamic_templates("scores", "scores") == ()


def test_pt_custom_elastic_annotation_get_new_default_mapping() -> None:
    """get_new_default_mapping should default to None so normal conversion wins."""
    assert _ConcreteElasticAnnotation.get_new_default_mapping(Mapping[str, str]) is None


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
def test_pt_custom_elastic_annotation_modify_mapping(
    mapping: Mapping[str, Any], expected: dict[str, Any]
) -> None:
    """modify_mapping should return a dict copy without changing keys."""
    assert _ConcreteElasticAnnotation.modify_mapping(str, mapping) == expected


@pytest.mark.parametrize(
    "annotation_cls",
    [
        PtElasticKeywordField,
        PtElasticTextAndKeywordField,
        PtElasticTextField,
    ],
)
def test_pt_elastic_string_marker_validate_type_hint(
    annotation_cls: type[PtCustomElasticAnnotation],
) -> None:
    """String markers should require a str field and reject non-strings."""
    assert annotation_cls.__dict__["python_type"] is str
    assert annotation_cls.validate_type_hint(str) is None
    assert PtCustomElasticAnnotation.get_valid_custom_annotations(
        Annotated[str, annotation_cls]
    ) == (annotation_cls,)

    with pytest.raises(
        TypeError,
        match=rf"{annotation_cls.__name__} requires a str field",
    ):
        annotation_cls.validate_type_hint(int)


def test_pt_elastic_keyword_field_get_new_default_mapping() -> None:
    """get_new_default_mapping should return the keyword mapping."""
    assert PtElasticKeywordField.get_new_default_mapping(str) == {"type": "keyword"}


def test_pt_elastic_text_field_get_new_default_mapping() -> None:
    """get_new_default_mapping should return the text-only mapping."""
    assert PtElasticTextField.get_new_default_mapping(str) == {"type": "text"}


def test_pt_elastic_text_and_keyword_field_get_new_default_mapping() -> None:
    """get_new_default_mapping should return the text + keyword multi-field mapping."""
    assert PtElasticTextAndKeywordField.get_new_default_mapping(str) == {
        "type": "text",
        "fields": {"keyword": {"type": "keyword", "ignore_above": 256}},
    }


@pytest.mark.parametrize(
    "annotation_cls",
    [
        PtElasticFlattenedDictField,
        PtElasticNestedField,
        PtElasticObjectField,
    ],
)
def test_pt_elastic_dict_marker_validate_type_hint(
    annotation_cls: type[PtCustomElasticAnnotation],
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


def test_pt_elastic_flattened_dict_field_get_new_default_mapping() -> None:
    """get_new_default_mapping should return the flattened mapping."""
    assert PtElasticFlattenedDictField.get_new_default_mapping(dict[str, int]) == {
        "type": "flattened"
    }


def test_pt_elastic_nested_field_get_new_default_mapping() -> None:
    """get_new_default_mapping should return the nested mapping."""
    assert PtElasticNestedField.get_new_default_mapping(dict[str, int]) == {
        "type": "nested"
    }


def test_pt_elastic_object_field_get_new_default_mapping() -> None:
    """get_new_default_mapping should return the object mapping."""
    assert PtElasticObjectField.get_new_default_mapping(dict[str, int]) == {
        "type": "object"
    }


def test_pt_elastic_skip_indexing_field_validate_type_hint() -> None:
    """SkipIndexingField should accept any field type."""
    assert PtElasticSkipIndexingField.__dict__["python_type"] is None
    assert PtElasticSkipIndexingField.validate_type_hint(int) is None
    assert PtElasticSkipIndexingField.validate_type_hint(str) is None


def test_pt_elastic_skip_indexing_field_modify_mapping() -> None:
    """modify_mapping should set index false while preserving other keys."""
    assert PtElasticSkipIndexingField.modify_mapping(str, _TEXT_WITH_KEYWORD) == {
        **_TEXT_WITH_KEYWORD,
        "index": False,
    }
    assert PtElasticSkipIndexingField.modify_mapping(
        int, MappingProxyType({"type": "long"})
    ) == {"type": "long", "index": False}


def test_pt_elastic_disable_doc_values_field_validate_type_hint() -> None:
    """DisableDocValuesField should accept any field type."""
    assert PtElasticDisableDocValuesField.__dict__["python_type"] is None
    assert PtElasticDisableDocValuesField.validate_type_hint(float) is None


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
            {"type": "long"},
            {"type": "long", "doc_values": False},
        ),
        (
            {"type": "double"},
            {"type": "double", "doc_values": False},
        ),
        (
            {"type": "boolean"},
            {"type": "boolean", "doc_values": False},
        ),
        (
            {"type": "date"},
            {"type": "date", "doc_values": False},
        ),
        (
            {"type": "ip"},
            {"type": "ip", "doc_values": False},
        ),
        (
            {"type": "flattened"},
            {"type": "flattened", "doc_values": False},
        ),
        (
            _TEXT_WITH_KEYWORD,
            {
                "type": "text",
                "fields": {"keyword": {"type": "keyword", "doc_values": False}},
            },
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
def test_pt_elastic_disable_doc_values_field_modify_mapping(
    mapping: Mapping[str, Any], expected: dict[str, Any]
) -> None:
    """modify_mapping should disable doc_values on supported field mappings and text+keyword multi-fields."""
    assert PtElasticDisableDocValuesField.modify_mapping(str, mapping) == expected


@pytest.mark.parametrize(
    "mapping",
    [
        {},
        {"type": "text"},
        MappingProxyType({"type": "text"}),
        {"type": "object"},
        {"type": "nested"},
        {"type": "binary"},
        {"type": "dense_vector"},
        {"type": "text", "fields": "not-a-mapping"},
        {"type": "text", "fields": {"keyword": "not-a-mapping"}},
        {"type": "text", "fields": {"keyword": {"type": "text"}}},
        {"type": "text", "fields": {"raw": {"type": "keyword"}}},
    ],
)
def test_pt_elastic_disable_doc_values_field_modify_mapping_invalid_raises(
    mapping: Mapping[str, Any],
) -> None:
    """modify_mapping should raise ValueError when applied to field types that do not support doc_values."""
    mapping_type = mapping.get("type")
    with pytest.raises(
        ValueError,
        match=r"PtElasticDisableDocValuesField cannot disable doc_values on Elasticsearch field type",
    ) as exc_info:
        PtElasticDisableDocValuesField.modify_mapping(str, mapping)

    assert str(exc_info.value) == (
        f"PtElasticDisableDocValuesField cannot disable doc_values on Elasticsearch field type {mapping_type!r}; "
        f"got mapping={dict(mapping)!r} for type_hint={str!r}"
    )


def test_annotations_elastic_module_exports() -> None:
    """Public annotation classes should remain exported from the package module."""
    assert (
        annotations_elastic_mod.PtCustomElasticAnnotation is PtCustomElasticAnnotation
    )
    assert (
        annotations_elastic_mod.PtElasticDisableDocValuesField
        is PtElasticDisableDocValuesField
    )
    assert (
        annotations_elastic_mod.PtElasticFlattenedDictField
        is PtElasticFlattenedDictField
    )
    assert annotations_elastic_mod.PtElasticKeywordField is PtElasticKeywordField
    assert annotations_elastic_mod.PtElasticNestedField is PtElasticNestedField
    assert annotations_elastic_mod.PtElasticObjectField is PtElasticObjectField
    assert (
        annotations_elastic_mod.PtElasticSkipIndexingField is PtElasticSkipIndexingField
    )
    assert (
        annotations_elastic_mod.PtElasticTextAndKeywordField
        is PtElasticTextAndKeywordField
    )
    assert annotations_elastic_mod.PtElasticTextField is PtElasticTextField
