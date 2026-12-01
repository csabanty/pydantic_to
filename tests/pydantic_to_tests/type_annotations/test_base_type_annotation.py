"""Tests for pydantic_to.type_annotations.base_type_annotation.BaseTypeAnnotation."""

from __future__ import annotations

from typing import Annotated, Any

import pytest

from pydantic_to.dtos.pt_config import PydanticToOutputType
from pydantic_to.type_annotations.base_type_annotation import BaseTypeAnnotation


class _FakeElasticStrAnnotation(BaseTypeAnnotation):
    """Local Elastic annotation that requires a str field."""

    output_type = PydanticToOutputType.ELASTIC
    python_type = str


class _FakeElasticAnyAnnotation(BaseTypeAnnotation):
    """Local Elastic annotation that accepts any Python field type."""

    output_type = PydanticToOutputType.ELASTIC
    python_type = None


class _FakeTypescriptStrAnnotation(BaseTypeAnnotation):
    """Local TypeScript annotation used to prove output_type filtering."""

    output_type = PydanticToOutputType.TYPESCRIPT
    python_type = str


class _FakeElasticSubclassWrongOutput(_FakeElasticStrAnnotation):
    """Subclass that keeps the Elastic hierarchy but switches output_type."""

    output_type = PydanticToOutputType.TYPESCRIPT


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        (str, ()),
        (list[str], ()),
        (Annotated[str, "not-a-type"], ()),
        (Annotated[str, object], ()),
        (
            Annotated[str, _FakeTypescriptStrAnnotation],
            (),
        ),
        (
            Annotated[str, _FakeElasticSubclassWrongOutput],
            (),
        ),
        (
            Annotated[str, _FakeElasticStrAnnotation],
            (_FakeElasticStrAnnotation,),
        ),
        (
            Annotated[
                str,
                "meta",
                _FakeElasticStrAnnotation,
                _FakeTypescriptStrAnnotation,
                _FakeElasticAnyAnnotation,
            ],
            # Sibling Elastic annotations are not subclasses of each other, so only
            # the lookup class itself (and its subclasses) survive the issubclass filter.
            (_FakeElasticStrAnnotation,),
        ),
        (
            list[Annotated[str, _FakeElasticStrAnnotation]],
            (_FakeElasticStrAnnotation,),
        ),
        (
            dict[str, Annotated[str, _FakeElasticStrAnnotation]],
            (_FakeElasticStrAnnotation,),
        ),
        (
            list[dict[str, Annotated[str, _FakeElasticStrAnnotation]]],
            (_FakeElasticStrAnnotation,),
        ),
        (
            Annotated[str, _FakeElasticStrAnnotation] | None,
            (_FakeElasticStrAnnotation,),
        ),
    ],
)
def test_get_annotations(
    type_hint: object, expected: tuple[type[BaseTypeAnnotation], ...]
) -> None:
    """get_annotations should discover matching annotations across nested type hints."""
    assert _FakeElasticStrAnnotation.get_annotations(type_hint) == expected


def test_get_annotations_filters_by_lookup_class() -> None:
    """get_annotations should only keep subclasses of the class used for lookup."""
    type_hint = Annotated[str, _FakeElasticStrAnnotation, _FakeElasticAnyAnnotation]

    assert _FakeElasticAnyAnnotation.get_annotations(type_hint) == (
        _FakeElasticAnyAnnotation,
    )
    assert _FakeTypescriptStrAnnotation.get_annotations(type_hint) == ()


def test_validate_type_hint_allows_any_when_python_type_is_none() -> None:
    """validate_type_hint should no-op when python_type is None."""
    assert _FakeElasticAnyAnnotation.validate_type_hint(int) is None
    assert _FakeElasticAnyAnnotation.validate_type_hint(Annotated[int, "x"]) is None


@pytest.mark.parametrize(
    "type_hint",
    [
        str,
        Annotated[str, "meta"],
        str | None,
        Annotated[str | None, "meta"],
    ],
)
def test_validate_type_hint_accepts_compatible_types(type_hint: object) -> None:
    """validate_type_hint should accept fields assignable to python_type."""
    assert _FakeElasticStrAnnotation.validate_type_hint(type_hint) is None


@pytest.mark.parametrize(
    "type_hint",
    [
        int,
        Annotated[int, "meta"],
        list[str],
        Any,
    ],
)
def test_validate_type_hint_rejects_incompatible_types(type_hint: object) -> None:
    """validate_type_hint should raise when the field type is incompatible."""
    with pytest.raises(
        TypeError,
        match=r"_FakeElasticStrAnnotation requires a str field, got type_hint=",
    ) as exc_info:
        _FakeElasticStrAnnotation.validate_type_hint(type_hint)

    assert str(exc_info.value) == (
        f"_FakeElasticStrAnnotation requires a str field, got type_hint={type_hint!r}"
    )
