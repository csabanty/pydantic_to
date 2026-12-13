"""Tests for pydantic_to.pt_custom_annotations.base_type_annotation.BaseCustomTypeAnnotation."""

from __future__ import annotations

import sys
from typing import Annotated, Any, NewType

import pytest
from typing_extensions import NotRequired, Required

if sys.version_info >= (3, 15):
    from typing import TypeForm
else:
    from typing_extensions import TypeForm

from collections.abc import Mapping

from pydantic_to.pt_config.pt_config import PtOutputType
from pydantic_to.pt_custom_annotations import PtElasticFlattenedDictField
from pydantic_to.pt_custom_annotations.base_type_annotation import (
    BaseCustomTypeAnnotation,
)
from pydantic_to_fixtures import SupportedExampleEnum
from pydantic_to_fixtures.pydantic_to_fixture_factories import (
    TestBaseCustomTypeAnnotationFactory,
)


class _FakeElasticAnyAnnotation(BaseCustomTypeAnnotation):
    """Local Elastic annotation that accepts any Python field type."""

    output_type = PtOutputType.ELASTIC
    python_type = None


class _FakeElasticStrAnnotation(BaseCustomTypeAnnotation):
    """Local Elastic annotation that requires a str field."""

    output_type = PtOutputType.ELASTIC
    python_type = str


class _FakeElasticSubclassWrongOutput(_FakeElasticStrAnnotation):
    """Subclass that keeps the Elastic hierarchy but switches output_type."""

    output_type = PtOutputType.TYPESCRIPT


class _FakeTypescriptStrAnnotation(BaseCustomTypeAnnotation):
    """Local TypeScript annotation used to prove output_type filtering."""

    output_type = PtOutputType.TYPESCRIPT
    python_type = str


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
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
        (Annotated[str, "not-a-type"], ()),
        (
            Annotated[str, _FakeElasticStrAnnotation],
            (_FakeElasticStrAnnotation,),
        ),
        (
            Annotated[str, _FakeElasticStrAnnotation] | None,
            (_FakeElasticStrAnnotation,),
        ),
        (
            Annotated[str, _FakeElasticSubclassWrongOutput],
            (),
        ),
        (
            Annotated[str, _FakeTypescriptStrAnnotation],
            (),
        ),
        (Annotated[str, object], ()),
        (
            dict[str, Annotated[str, _FakeElasticStrAnnotation]],
            (_FakeElasticStrAnnotation,),
        ),
        (
            list[Annotated[str, _FakeElasticStrAnnotation]],
            (_FakeElasticStrAnnotation,),
        ),
        (
            list[dict[str, Annotated[str, _FakeElasticStrAnnotation]]],
            (_FakeElasticStrAnnotation,),
        ),
        (list[str], ()),
        (str, ()),
    ],
)
def test_get_valid_custom_annotations(
    type_hint: TypeForm[object], expected: tuple[type[BaseCustomTypeAnnotation], ...]
) -> None:
    """get_valid_custom_annotations should discover matching annotations across nested type hints."""
    assert _FakeElasticStrAnnotation.get_valid_custom_annotations(type_hint) == expected


def test_get_valid_custom_annotations_filters_by_lookup_class() -> None:
    """get_valid_custom_annotations should only keep subclasses of the class used for lookup."""
    type_hint = Annotated[str, _FakeElasticStrAnnotation, _FakeElasticAnyAnnotation]

    assert _FakeElasticAnyAnnotation.get_valid_custom_annotations(type_hint) == (
        _FakeElasticAnyAnnotation,
    )
    assert _FakeTypescriptStrAnnotation.get_valid_custom_annotations(type_hint) == ()


def test_get_valid_custom_annotations_outer_wrapper_preserves_nested_metadata() -> None:
    """Recursive lookup reaches element metadata even when the collection itself is Annotated."""
    type_hint = Annotated[
        list[Annotated[str, _FakeElasticStrAnnotation]] | None, "outer"
    ]

    assert _FakeElasticStrAnnotation.get_valid_custom_annotations(type_hint) == (
        _FakeElasticStrAnnotation,
    )
    assert _FakeElasticStrAnnotation.get_valid_custom_annotations(
        type_hint, recursive=True
    ) == (_FakeElasticStrAnnotation,)
    assert (
        _FakeElasticStrAnnotation.get_valid_custom_annotations(
            type_hint, recursive=False
        )
        == ()
    )


@pytest.mark.parametrize(
    "type_hint",
    (
        Annotated[int, _FakeElasticStrAnnotation],
        Annotated[int | str, _FakeElasticStrAnnotation],
        list[Annotated[int, _FakeElasticStrAnnotation]],
        dict[str, Annotated[int, _FakeElasticStrAnnotation]],
        Required[Annotated[int, _FakeElasticStrAnnotation]],
        NotRequired[Annotated[int, _FakeElasticStrAnnotation]],
    ),
)
def test_get_valid_custom_annotations_enforces_type_compatibility(
    type_hint: TypeForm[object],
) -> None:
    """Discovering a marker validates the value carrying it, including collection elements."""
    with pytest.raises(
        TypeError, match="_FakeElasticStrAnnotation requires a str field"
    ):
        _FakeElasticStrAnnotation.get_valid_custom_annotations(type_hint)


def test_get_valid_custom_annotations_shallow_validates_elements() -> None:
    """Shallow lookup validates child markers before omitting them from its return value."""
    hint = list[Annotated[int, _FakeElasticStrAnnotation]]

    with pytest.raises(
        TypeError, match="_FakeElasticStrAnnotation requires a str field"
    ):
        _FakeElasticStrAnnotation.get_valid_custom_annotations(hint, recursive=False)


@pytest.mark.parametrize(
    "type_hint",
    (
        Required[Annotated[str, _FakeElasticStrAnnotation]],
        NotRequired[Annotated[str, _FakeElasticStrAnnotation]],
        Annotated[str, _FakeElasticStrAnnotation] | int,
        NewType("AnnotatedName", Annotated[str, _FakeElasticStrAnnotation]),
    ),
)
def test_get_valid_custom_annotations_validates_local_value(
    type_hint: TypeForm[object],
) -> None:
    """A valid marker on one union branch remains valid when another branch differs."""
    assert _FakeElasticStrAnnotation.get_valid_custom_annotations(type_hint) == (
        _FakeElasticStrAnnotation,
    )


@pytest.mark.parametrize(
    "type_hint",
    [
        Annotated[str | None, "meta"],
        Annotated[str, "meta"],
        SupportedExampleEnum | str,
        str,
        str | None,
    ],
)
def test_validate_type_hint_accepts_compatible_types(
    type_hint: TypeForm[object],
) -> None:
    """validate_type_hint should accept fields assignable to python_type."""
    assert _FakeElasticStrAnnotation.validate_type_hint(type_hint) is None


@pytest.mark.parametrize(
    "type_hint",
    (
        Annotated[dict[str, int] | Mapping[str, str] | None, "choices"],
        dict[str, int] | Mapping[str, str],
    ),
)
def test_validate_type_hint_accepts_mapping_unions(type_hint: TypeForm[object]) -> None:
    """Each allowed dictionary choice satisfies an annotation that requires a mapping."""
    assert PtElasticFlattenedDictField.validate_type_hint(type_hint) is None


def test_validate_type_hint_allows_any_when_python_type_is_none() -> None:
    """validate_type_hint should no-op when python_type is None."""
    assert _FakeElasticAnyAnnotation.validate_type_hint(int) is None
    assert _FakeElasticAnyAnnotation.validate_type_hint(Annotated[int, "x"]) is None


@pytest.mark.parametrize(
    "type_hint",
    [
        Annotated[int | str | None, "mixed"],
        Annotated[int, "meta"],
        Any,
        int,
        int | str,
        list[str],
    ],
)
def test_validate_type_hint_rejects_incompatible_types(
    type_hint: TypeForm[object],
) -> None:
    """validate_type_hint should raise when the field type is incompatible."""
    with pytest.raises(
        TypeError,
        match=r"_FakeElasticStrAnnotation requires a str field, got type_hint=",
    ) as exc_info:
        _FakeElasticStrAnnotation.validate_type_hint(type_hint)

    assert str(exc_info.value) == (
        f"_FakeElasticStrAnnotation requires a str field, got type_hint={type_hint!r}"
    )


def test_validate_type_hint_rejects_mixed_mapping_union() -> None:
    """A string choice makes a union incompatible with a mapping-only annotation."""
    type_hint = dict[str, int] | str
    with pytest.raises(TypeError) as exc_info:
        PtElasticFlattenedDictField.validate_type_hint(type_hint)

    assert str(exc_info.value) == (
        f"PtElasticFlattenedDictField requires a Mapping field, got type_hint={type_hint!r}"
    )


@pytest.mark.parametrize(
    "abstract_property",
    (BaseCustomTypeAnnotation.output_type, BaseCustomTypeAnnotation.python_type),
)
def test_base_abstract_properties(abstract_property: property) -> None:
    """Abstract property bodies should raise until a subclass supplies their values."""
    assert abstract_property.fget is not None

    with (
        TestBaseCustomTypeAnnotationFactory.yield_fixture_unpatched() as annotation,
        pytest.raises(NotImplementedError),
    ):
        abstract_property.fget(annotation)
