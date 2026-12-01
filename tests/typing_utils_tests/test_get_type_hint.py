"""Tests for typing_utils.get_type_hint."""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import fields as dataclass_fields
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Any, Literal, Optional, Union

import pytest
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

from typing_utils import (
    get_list_element_expandable_model_type,
    get_list_element_pydantic_model_type,
    get_list_element_type,
    get_mapping_key_type,
    get_mapping_value_type,
    get_pydantic_model_type_hints,
    get_set_element_type,
    get_type_from_type_hint,
)
from typing_utils_fixtures.supported_type_cases import (
    SUPPORTED_ARBITRARY_TYPE_CASES,
    SUPPORTED_DATACLASS_TYPE_CASES,
    SUPPORTED_STANDARD_TYPE_CASES,
    SUPPORTED_TYPE_CASES,
    SupportedPydanticDataclass,
    SupportedStdDataclass,
    SupportedTypeCase,
    SupportedTypesDataclass,
    SupportedTypesModel,
    SupportedTypesModelArbitrary,
    require_unique_supported_type_field_names,
    supported_types_model_for_case,
)

_AnnotatedIntLike = Annotated[int, BeforeValidator(lambda v: int(v)), Field(ge=0)]
_AnnotatedIntLikeNullable = Annotated[
    None | _AnnotatedIntLike, BeforeValidator(lambda v: v)
]
_AnnotatedDecimalLike = Annotated[
    Decimal, BeforeValidator(lambda v: Decimal(str(v))), Field(max_digits=18)
]
_AnnotatedDateLike = Annotated[date, BeforeValidator(lambda v: v)]
_AnnotatedDateLikeNullable = Annotated[
    None | _AnnotatedDateLike, BeforeValidator(lambda v: v)
]
_AnnotatedDatetimeLike = Annotated[datetime, BeforeValidator(lambda v: v)]


class _HintNestedModel(BaseModel):
    """Nested model for type-hint helper tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    flag: bool


class _HintBaseModel(BaseModel):
    """Inherited base fields used to exercise get_pydantic_model_type_hints MRO merging."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    base_label: Annotated[str, "base-meta"]


class _HintExampleModel(_HintBaseModel):
    """Model covering optional, annotated, nested, and collection annotations."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    count: int | None = None
    labeled: Annotated[str, "label"]
    nested: _HintNestedModel
    tags: list[str]


class _HintDeepOptionalModel(BaseModel):
    """Model covering nested optional annotated aliases."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    amount: _AnnotatedDecimalLike | None = None
    founded: _AnnotatedDateLikeNullable = None
    values: list[int] | None = None


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        pytest.param(
            Annotated[Annotated[datetime, "inner"] | None, "outer"],
            datetime,
            id="double-annotated-pep604-datetime",
        ),
        pytest.param(
            Annotated[Annotated[int | None, "inner"], "outer"],
            int,
            id="double-annotated-optional",
        ),
        pytest.param(
            Annotated[Annotated[int, "inner"], "outer"],
            int,
            id="double-annotated",
        ),
        pytest.param(
            Annotated[None | Annotated[date, "inner"], "outer"],
            date,
            id="annotated-none-first-inner-annotated-date",
        ),
        pytest.param(
            Annotated[Optional[Annotated[datetime, "inner"]], "outer"],  # noqa: UP045 (intentionally cover legacy optionals)
            datetime,
            id="double-annotated-optional-datetime",
        ),
        pytest.param(
            Annotated[Optional[int], "x"],  # noqa: UP045
            int,
            id="annotated-optional-typing",
        ),
        pytest.param(
            Annotated[Union[Annotated[datetime, "inner"], None], "outer"],  # noqa: UP007
            datetime,
            id="double-annotated-typing-union-datetime",
        ),
        pytest.param(
            Annotated[Union[int, None], "x"],  # noqa: UP007
            int,
            id="annotated-typing-union-int-none",
        ),
        pytest.param(
            Annotated[Union[int, str], "x"],  # noqa: UP007
            Union[int, str],  # noqa: UP007
            id="annotated-union-without-none-kept",
        ),
        pytest.param(
            Annotated[_AnnotatedDateLikeNullable, "meta"],
            date,
            id="annotated-over-nullable-date-alias",
        ),
        pytest.param(
            Annotated[_AnnotatedIntLike, "meta"], int, id="annotated-over-alias"
        ),
        pytest.param(
            Annotated[_HintNestedModel | None, "x"],
            _HintNestedModel,
            id="annotated-optional-pydantic-model",
        ),
        pytest.param(Annotated[int | None, "x"], int, id="annotated-optional-pep604"),
        pytest.param(Annotated[int, "x"], int, id="annotated-int"),
        pytest.param(
            Annotated[list[int], "x"] | None, list[int], id="optional-annotated-list"
        ),
        pytest.param(
            Annotated[list[str] | None, "x"], list[str], id="annotated-optional-list"
        ),
        pytest.param(Annotated[str, "x"], str, id="annotated-str"),
        pytest.param(Any, Any, id="any"),
        pytest.param(Decimal, Decimal, id="decimal"),
        pytest.param(Literal["a", "b"], Literal["a", "b"], id="literal"),
        pytest.param(Mapping[str, float], Mapping[str, float], id="mapping"),
        pytest.param(None, None, id="none"),
        pytest.param(
            None | Annotated[list[str] | None, "x"],
            list[str],
            id="none-first-annotated-optional-list",
        ),
        pytest.param(None | int, int, id="none-first-int"),
        pytest.param(None | str | None, str, id="none-str-none"),
        pytest.param(
            Optional[Annotated[_AnnotatedIntLike, "meta"]],  # noqa: UP045
            int,
            id="optional-annotated-over-alias",
        ),
        pytest.param(
            Optional[Annotated[str, "x"]],  # noqa: UP045
            str,
            id="optional-wrapping-annotated",
        ),
        pytest.param(
            Optional[_HintExampleModel],  # noqa: UP045
            _HintExampleModel,
            id="optional-model",
        ),
        pytest.param(Optional[date], date, id="optional-date-typing"),  # noqa: UP045
        pytest.param(Optional[int], int, id="optional-int-typing"),  # noqa: UP045
        pytest.param(Optional[str], str, id="optional-str-typing"),  # noqa: UP045
        pytest.param(Sequence[str], Sequence[str], id="sequence"),
        pytest.param(Union[None, date], date, id="union-none-date"),  # noqa: UP007
        pytest.param(
            Union[_HintExampleModel, None],  # noqa: UP007
            _HintExampleModel,
            id="union-model-none",
        ),
        pytest.param(Union[date, None], date, id="union-date-none"),  # noqa: UP007
        pytest.param(Union[int, None], int, id="union-int-none"),  # noqa: UP007
        pytest.param(Union[int, str], Union[int, str], id="union-int-str-no-none"),  # noqa: UP007
        pytest.param(Union[str, None], str, id="union-str-none"),  # noqa: UP007
        pytest.param(_AnnotatedDateLike, date, id="alias-date-like"),
        pytest.param(_AnnotatedDateLikeNullable, date, id="alias-date-like-nullable"),
        pytest.param(_AnnotatedDatetimeLike, datetime, id="alias-datetime-like"),
        pytest.param(_AnnotatedDecimalLike, Decimal, id="alias-decimal-like"),
        pytest.param(_AnnotatedIntLike, int, id="alias-int-like"),
        pytest.param(_AnnotatedIntLikeNullable, int, id="alias-int-like-nullable"),
        pytest.param(_HintExampleModel, _HintExampleModel, id="pydantic-model"),
        pytest.param(
            _HintExampleModel | None, _HintExampleModel, id="optional-pydantic-model"
        ),
        pytest.param(_HintNestedModel, _HintNestedModel, id="pydantic-nested-model"),
        pytest.param(bool, bool, id="bool"),
        pytest.param(bytes, bytes, id="bytes"),
        pytest.param(complex, complex, id="complex"),
        pytest.param(date, date, id="date"),
        pytest.param(datetime, datetime, id="datetime"),
        pytest.param(
            dict[str, _HintNestedModel] | None,
            dict[str, _HintNestedModel],
            id="optional-dict-of-model",
        ),
        pytest.param(dict[str, int], dict[str, int], id="dict-str-int"),
        pytest.param(
            dict[str, str | None], dict[str, str | None], id="dict-optional-val"
        ),
        pytest.param(float, float, id="float"),
        pytest.param(frozenset[int], frozenset[int], id="frozenset"),
        pytest.param(int, int, id="int"),
        pytest.param(int | None, int, id="optional-int-pep604"),
        pytest.param(int | str | None, int, id="union-int-str-none-keeps-first"),
        pytest.param(
            list[_HintNestedModel],
            list[_HintNestedModel],
            id="list-of-pydantic-model",
        ),
        pytest.param(
            list[_HintNestedModel] | None,
            list[_HintNestedModel],
            id="optional-list-of-pydantic-model",
        ),
        pytest.param(list[int], list[int], id="list-int"),
        pytest.param(list[str], list[str], id="list-str"),
        pytest.param(list[str] | None, list[str], id="optional-list-str"),
        pytest.param(object, object, id="object"),
        pytest.param(set[str], set[str], id="set"),
        pytest.param(str, str, id="str"),
        pytest.param(str | None, str, id="optional-str-pep604"),
        pytest.param(tuple[int, ...], tuple[int, ...], id="tuple-variadic"),
        pytest.param(tuple[str, int], tuple[str, int], id="tuple-fixed"),
    ],
)
def test_get_type_from_type_hint(type_hint: object, expected: object) -> None:
    """get_type_from_type_hint should unwrap Optional/Annotated to the base type."""
    assert get_type_from_type_hint(type_hint) == expected


@pytest.mark.parametrize(
    "case",
    SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in SUPPORTED_TYPE_CASES],
)
def test_get_type_from_type_hint_supported_registry(case: SupportedTypeCase) -> None:
    """get_type_from_type_hint should match each SupportedTypeCase.unwrapped_type."""
    assert get_type_from_type_hint(case.python_type) == case.unwrapped_type


@pytest.mark.parametrize(
    "case",
    SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in SUPPORTED_TYPE_CASES],
)
def test_get_pydantic_model_type_hints_supported_types_model(
    case: SupportedTypeCase,
) -> None:
    """get_pydantic_model_type_hints should expose each SupportedTypes* field."""
    owner_model = supported_types_model_for_case(case)
    type_hints_dict = get_pydantic_model_type_hints(owner_model)

    assert case.field_name in type_hints_dict

    resolved_type = get_type_from_type_hint(type_hints_dict[case.field_name])
    # get_type_hints rewrites collections.abc.Callable[...] to typing.Callable[...], and those
    # compare unequal with == even though they are the same callable shape.
    if case.field_name == "callable_value":
        assert str(resolved_type) == "typing.Callable[[int], str]"
        return

    assert resolved_type == case.unwrapped_type


def test_supported_types_model_fields_match_registry() -> None:
    """SupportedTypesModel fields should stay in lockstep with standard cases."""
    field_names = tuple(case.field_name for case in SUPPORTED_STANDARD_TYPE_CASES)

    assert tuple(SupportedTypesModel.model_fields) == field_names
    assert len(field_names) == len(set(field_names))


def test_supported_types_model_arbitrary_fields_match_registry() -> None:
    """SupportedTypesModelArbitrary fields should stay in lockstep with arbitrary cases."""
    field_names = tuple(case.field_name for case in SUPPORTED_ARBITRARY_TYPE_CASES)

    assert tuple(SupportedTypesModelArbitrary.model_fields) == field_names
    assert len(field_names) == len(set(field_names))


@pytest.mark.parametrize(
    "case",
    SUPPORTED_DATACLASS_TYPE_CASES,
    ids=[case.field_name for case in SUPPORTED_DATACLASS_TYPE_CASES],
)
def test_get_pydantic_model_type_hints_supported_types_dataclass(
    case: SupportedTypeCase,
) -> None:
    """get_pydantic_model_type_hints should expose each SupportedTypesDataclass field."""
    type_hints_dict = get_pydantic_model_type_hints(SupportedTypesDataclass)

    assert case.field_name in type_hints_dict
    assert (
        get_type_from_type_hint(type_hints_dict[case.field_name]) == case.unwrapped_type
    )


def test_supported_types_dataclass_fields_match_registry() -> None:
    """SupportedTypesDataclass fields should stay in lockstep with dataclass cases."""
    field_names = tuple(case.field_name for case in SUPPORTED_DATACLASS_TYPE_CASES)

    assert tuple(field.name for field in dataclass_fields(SupportedTypesDataclass)) == (
        field_names
    )
    assert len(field_names) == len(set(field_names))


def test_require_unique_supported_type_field_names_rejects_duplicates() -> None:
    """require_unique_supported_type_field_names should raise on duplicate field names."""
    with pytest.raises(
        ValueError,
        match=r"SUPPORTED_TYPE_CASES has duplicate field_name values: \('any_url',\)",
    ):
        require_unique_supported_type_field_names(
            ("any_url", "amqp_dsn", "any_url"),
            registry_name="SUPPORTED_TYPE_CASES",
        )


@pytest.mark.parametrize(
    ("python_type", "expected"),
    [
        (list, Any),
        (list[int | None], int | None),
        (list[str], str),
    ],
)
def test_get_list_element_type(python_type: object, expected: object) -> None:
    """get_list_element_type should read args from an already-resolved list type."""
    assert get_list_element_type(python_type) == expected


@pytest.mark.parametrize(
    ("python_type", "expected"),
    [
        (frozenset, Any),
        (frozenset[str], str),
        (set, Any),
        (set[int], int),
    ],
)
def test_get_set_element_type(python_type: object, expected: object) -> None:
    """get_set_element_type should read args from an already-resolved set type."""
    assert get_set_element_type(python_type) == expected


@pytest.mark.parametrize(
    ("python_type", "expected_key", "expected_value"),
    [
        (Counter, str, Any),
        # Counter[T] only parameterizes the key; value defaults to Any like bare Mapping.
        (Counter[str], str, Any),
        (Mapping[str, float], str, float),
        (dict, str, Any),
        (dict[str, int], str, int),
    ],
)
def test_get_mapping_key_and_value_types(
    python_type: object,
    expected_key: object,
    expected_value: object,
) -> None:
    """get_mapping_key/value_type should read args from already-resolved mapping types."""
    assert get_mapping_key_type(python_type) == expected_key
    assert get_mapping_value_type(python_type) == expected_value


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        pytest.param("list", None, id="string-literal"),
        pytest.param(Annotated[_HintNestedModel, "x"], None, id="annotated-model"),
        pytest.param(
            Annotated[list[Annotated[_HintNestedModel, "inner"]], "outer"],
            _HintNestedModel,
            id="double-annotated-list-model",
        ),
        pytest.param(
            Annotated[list[_HintNestedModel] | None, "x"],
            _HintNestedModel,
            id="annotated-optional-list-model",
        ),
        pytest.param(
            Annotated[list[_HintNestedModel], "x"],
            _HintNestedModel,
            id="annotated-list-model",
        ),
        pytest.param(
            Annotated[list[_HintNestedModel], "x"] | None,
            _HintNestedModel,
            id="optional-annotated-list-model",
        ),
        pytest.param(Any, None, id="any"),
        pytest.param(Mapping[str, _HintNestedModel], None, id="mapping-of-model"),
        pytest.param(None, None, id="none"),
        pytest.param(
            None | list[_HintNestedModel],
            _HintNestedModel,
            id="none-first-list-model",
        ),
        pytest.param(
            Optional[list[_HintNestedModel]],  # noqa: UP045
            _HintNestedModel,
            id="optional-typing-list-model",
        ),
        pytest.param(
            Sequence[_HintNestedModel],
            _HintNestedModel,
            id="sequence-of-model",
        ),
        pytest.param(Union[list[_HintNestedModel], str], None, id="union-list-str"),  # noqa: UP007
        pytest.param(_HintNestedModel, None, id="bare-model"),
        pytest.param(_HintNestedModel | None, None, id="optional-model"),
        pytest.param(dict[str, _HintNestedModel], None, id="dict-of-model"),
        pytest.param(
            dict[str, _HintNestedModel] | None,
            None,
            id="optional-dict-of-model",
        ),
        pytest.param(frozenset[_HintNestedModel], None, id="frozenset-of-model"),
        pytest.param(int, None, id="int"),
        pytest.param(list, None, id="bare-list"),
        pytest.param(
            list[Annotated[_HintNestedModel | None, "x"]],
            _HintNestedModel,
            id="list-annotated-optional-model-element",
        ),
        pytest.param(
            list[Annotated[_HintNestedModel, "x"]],
            _HintNestedModel,
            id="list-annotated-model",
        ),
        pytest.param(list[Any], None, id="list-any"),
        pytest.param(
            list[_HintExampleModel],
            _HintExampleModel,
            id="list-example-model",
        ),
        pytest.param(
            list[_HintNestedModel | None],
            _HintNestedModel,
            id="list-optional-model-element",
        ),
        pytest.param(list[_HintNestedModel | str], None, id="list-union-model-str"),
        pytest.param(list[_HintNestedModel], _HintNestedModel, id="list-model"),
        pytest.param(
            list[_HintNestedModel] | None,
            _HintNestedModel,
            id="optional-list-model",
        ),
        pytest.param(list[int | None], None, id="list-optional-int"),
        pytest.param(list[int], None, id="list-int"),
        pytest.param(list[list[_HintNestedModel]], None, id="list-of-list-model"),
        pytest.param(list[str], None, id="list-str"),
        pytest.param(list[str] | None, None, id="optional-list-str"),
        pytest.param(set[_HintNestedModel], None, id="set-of-model"),
        pytest.param(str, None, id="str"),
        pytest.param(tuple[_HintNestedModel, ...], None, id="tuple-of-model"),
    ],
)
def test_get_list_element_pydantic_model_type(
    type_hint: object, expected: type[BaseModel] | None
) -> None:
    """get_list_element_pydantic_model_type should return BaseModel list elements only."""
    assert get_list_element_pydantic_model_type(type_hint) is expected


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        pytest.param(
            list[_HintNestedModel],
            _HintNestedModel,
            id="list-model",
        ),
        pytest.param(
            list[SupportedStdDataclass],
            SupportedStdDataclass,
            id="list-std-dataclass",
        ),
        pytest.param(
            list[SupportedPydanticDataclass],
            SupportedPydanticDataclass,
            id="list-pydantic-dataclass",
        ),
        pytest.param(
            list[SupportedStdDataclass] | None,
            SupportedStdDataclass,
            id="optional-list-dataclass",
        ),
        pytest.param(list[str], None, id="list-str"),
        pytest.param(SupportedStdDataclass, None, id="bare-dataclass"),
        pytest.param(list[list[SupportedStdDataclass]], None, id="list-of-list"),
    ],
)
def test_get_list_element_expandable_model_type(
    type_hint: object, expected: type | None
) -> None:
    """get_list_element_expandable_model_type should return BaseModel or dataclass elements."""
    assert get_list_element_expandable_model_type(type_hint) is expected


def test_get_pydantic_model_type_hints_dataclass() -> None:
    """get_pydantic_model_type_hints should resolve dataclass field hints."""
    type_hints_dict = get_pydantic_model_type_hints(SupportedStdDataclass)

    assert dict(type_hints_dict) == {}


def test_get_pydantic_model_type_hints() -> None:
    """get_pydantic_model_type_hints should expose resolved inherited and annotated field hints."""
    type_hints_dict = get_pydantic_model_type_hints(_HintExampleModel)

    assert set(type_hints_dict) == {
        "base_label",
        "count",
        "labeled",
        "nested",
        "tags",
    }
    assert get_type_from_type_hint(type_hints_dict["base_label"]) is str
    assert get_type_from_type_hint(type_hints_dict["count"]) is int
    assert get_type_from_type_hint(type_hints_dict["labeled"]) is str
    assert get_type_from_type_hint(type_hints_dict["nested"]) is _HintNestedModel
    assert get_type_from_type_hint(type_hints_dict["tags"]) == list[str]


def test_get_pydantic_model_type_hints_deep_optional_aliases() -> None:
    """get_pydantic_model_type_hints should preserve alias wrappers used by fields."""
    type_hints_dict = get_pydantic_model_type_hints(_HintDeepOptionalModel)

    assert get_type_from_type_hint(type_hints_dict["amount"]) is Decimal
    assert get_type_from_type_hint(type_hints_dict["founded"]) is date
    assert get_type_from_type_hint(type_hints_dict["values"]) == list[int]


def test_get_pydantic_model_type_hints_is_immutable() -> None:
    """Cached type hints dict must not be mutable by callers."""
    type_hints_dict = get_pydantic_model_type_hints(_HintExampleModel)

    with pytest.raises(TypeError):
        type_hints_dict["count"] = int  # type: ignore[index]


def test_get_pydantic_model_type_hints_base_model_only() -> None:
    """get_pydantic_model_type_hints on a leaf nested model should only include its fields."""
    type_hints_dict = get_pydantic_model_type_hints(_HintNestedModel)

    assert set(type_hints_dict) == {"flag"}
    assert get_type_from_type_hint(type_hints_dict["flag"]) is bool


def test_get_pydantic_model_type_hints_preserves_annotated_metadata() -> None:
    """Resolved annotations should keep Annotated wrappers (include_extras=True)."""
    type_hints_dict = get_pydantic_model_type_hints(_HintExampleModel)

    labeled = type_hints_dict["labeled"]
    assert labeled == Annotated[str, "label"]
    assert get_type_from_type_hint(labeled) is str


def test_get_pydantic_model_type_hints_inherited_field_keeps_base_meta() -> None:
    """Inherited Annotated fields should resolve with the parent metadata intact."""
    type_hints_dict = get_pydantic_model_type_hints(_HintExampleModel)

    assert type_hints_dict["base_label"] == Annotated[str, "base-meta"]
    assert get_type_from_type_hint(type_hints_dict["base_label"]) is str
