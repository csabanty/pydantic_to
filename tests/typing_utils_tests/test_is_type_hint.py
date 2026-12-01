"""Tests for typing_utils.is_type_hint."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Any, Literal, Optional, Union

import pytest
from freezegun import freeze_time
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

from typing_utils import (
    is_dataclass_type,
    is_dataclass_type_hint,
    is_date_type_hint,
    is_numeric_type_hint,
    is_optional_type_hint,
    is_pydantic_model_type,
    is_pydantic_type_hint,
    is_type_hint_with_marker,
)
from typing_utils_fixtures.supported_type_cases import (
    SUPPORTED_TYPE_CASES,
    SupportedPydanticDataclass,
    SupportedStdDataclass,
    SupportedTypeCase,
)

_AnnotatedIntLike = Annotated[int, BeforeValidator(lambda v: int(v)), Field(ge=0)]
_AnnotatedIntLikeNullable = Annotated[
    None | _AnnotatedIntLike, BeforeValidator(lambda v: v)
]
_AnnotatedDecimalLike = Annotated[
    Decimal, BeforeValidator(lambda v: Decimal(str(v))), Field(max_digits=18)
]
_AnnotatedFloatLike = Annotated[float, BeforeValidator(lambda v: float(v))]
_AnnotatedDateLike = Annotated[date, BeforeValidator(lambda v: v)]
_AnnotatedDateLikeNullable = Annotated[
    None | _AnnotatedDateLike, BeforeValidator(lambda v: v)
]
_AnnotatedDatetimeLike = Annotated[datetime, BeforeValidator(lambda v: v)]
_AnnotatedDatetimeLikeNullable = Annotated[
    None | _AnnotatedDatetimeLike, BeforeValidator(lambda v: v)
]
_AnnotatedStrLike = Annotated[str, BeforeValidator(lambda v: str(v))]


class _HintNestedModel(BaseModel):
    """Nested model for type-hint helper tests."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    flag: bool


class _HintExampleModel(BaseModel):
    """Model covering optional and nested annotations."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    count: int | None = None
    nested: _HintNestedModel


class _CustomDate(date):
    """Custom date subclass used to verify issubclass-based date detection."""


class _CustomDatetime(datetime):
    """Custom datetime subclass used to verify issubclass-based date detection."""


class _MarkerParent:
    """Parent Annotated metadata marker."""


class _MarkerChild(_MarkerParent):
    """Child Annotated metadata marker used for inheritance checks."""


class _MarkerOther:
    """Unrelated Annotated metadata marker."""


class _MarkerGrandchild(_MarkerChild):
    """Grandchild marker for deeper inheritance checks."""


# type_hint, is_date, is_numeric, is_optional, is_pydantic
# Keep Optional / Union / PEP 604 forms so both legacy typing and modern unions stay covered.
_CLASSIFICATION_CASES: tuple[tuple[Any, bool, bool, bool, bool], ...] = (
    (Annotated[Annotated[date | None, "inner"], "outer"], True, False, True, False),
    (Annotated[Annotated[int, "inner"], "outer"], False, True, False, False),
    (Annotated[Decimal, "x"], False, True, False, False),
    (Annotated[None | _AnnotatedDateLike, "outer"], True, False, True, False),
    (Annotated[None | _AnnotatedIntLike, "outer"], False, True, True, False),
    (Annotated[Optional[_AnnotatedDatetimeLike], "outer"], True, False, True, False),  # noqa: UP045
    (Annotated[Optional[int], "x"], False, True, True, False),  # noqa: UP045
    (Annotated[Union[_AnnotatedDatetimeLike, None], "outer"], True, False, True, False),  # noqa: UP007
    (Annotated[Union[int, None], "x"], False, True, True, False),  # noqa: UP007
    (Annotated[_AnnotatedDateLikeNullable, "meta"], True, False, True, False),
    (Annotated[_AnnotatedDatetimeLike | None, "outer"], True, False, True, False),
    (Annotated[_AnnotatedIntLike, "meta"], False, True, False, False),
    (Annotated[_CustomDatetime | None, "x"], True, False, True, False),
    (Annotated[_HintNestedModel | None, "x"], False, False, True, True),
    (Annotated[_HintNestedModel, "x"], False, False, False, True),
    (Annotated[bool, "x"], False, False, False, False),
    (Annotated[date | None, "x"], True, False, True, False),
    (Annotated[date, "x"], True, False, False, False),
    (Annotated[datetime, "x"], True, False, False, False),
    (Annotated[float, "x"], False, True, False, False),
    (Annotated[int | None, "x"], False, True, True, False),
    (Annotated[int, "x"], False, True, False, False),
    (Annotated[list[int], "x"] | None, False, False, True, False),
    (Annotated[list[str] | None, "x"], False, False, True, False),
    (Annotated[str, "x"], False, False, False, False),
    (Any, False, False, False, False),
    (BaseModel, False, False, False, True),
    (Decimal, False, True, False, False),
    (Decimal | None, False, True, True, False),
    (Literal["a"], False, False, False, False),
    (Mapping[str, float], False, False, False, False),
    (None, False, False, False, False),
    (None | int, False, True, True, False),
    (Optional[Annotated[_AnnotatedIntLike, "meta"]], False, True, True, False),  # noqa: UP045
    (Optional[Annotated[_CustomDate, "x"]], True, False, True, False),  # noqa: UP045
    (Optional[Annotated[_HintExampleModel, "x"]], False, False, True, True),  # noqa: UP045
    (Optional[Annotated[date, "x"]], True, False, True, False),  # noqa: UP045
    (Optional[Annotated[str, "x"]], False, False, True, False),  # noqa: UP045
    (Optional[Decimal], False, True, True, False),  # noqa: UP045
    (Optional[_HintExampleModel], False, False, True, True),  # noqa: UP045
    (Optional[date], True, False, True, False),  # noqa: UP045
    (Optional[datetime], True, False, True, False),  # noqa: UP045
    (Optional[float], False, True, True, False),  # noqa: UP045
    (Optional[int], False, True, True, False),  # noqa: UP045
    (Optional[str], False, False, True, False),  # noqa: UP045
    (Union[Decimal, None], False, True, True, False),  # noqa: UP007
    (Union[_HintExampleModel, None], False, False, True, True),  # noqa: UP007
    (Union[date, None], True, False, True, False),  # noqa: UP007
    (Union[datetime, None], True, False, True, False),  # noqa: UP007
    (Union[float, None], False, True, True, False),  # noqa: UP007
    (Union[int, None], False, True, True, False),  # noqa: UP007
    (Union[int, _HintExampleModel], False, False, False, False),  # noqa: UP007
    (Union[int, str], False, False, False, False),  # noqa: UP007
    (Union[str, None], False, False, True, False),  # noqa: UP007
    (_AnnotatedDateLike, True, False, False, False),
    (_AnnotatedDateLikeNullable, True, False, True, False),
    (_AnnotatedDatetimeLike, True, False, False, False),
    (_AnnotatedDatetimeLikeNullable, True, False, True, False),
    (_AnnotatedDecimalLike, False, True, False, False),
    (_AnnotatedDecimalLike | None, False, True, True, False),
    (_AnnotatedFloatLike, False, True, False, False),
    (_AnnotatedIntLike, False, True, False, False),
    (_AnnotatedIntLikeNullable, False, True, True, False),
    (_AnnotatedStrLike, False, False, False, False),
    (_CustomDate, True, False, False, False),
    (_CustomDatetime, True, False, False, False),
    (_HintExampleModel, False, False, False, True),
    (_HintExampleModel | None, False, False, True, True),
    (_HintNestedModel, False, False, False, True),
    (bool, False, False, False, False),
    (bytes, False, False, False, False),
    (complex, False, True, False, False),
    (date, True, False, False, False),
    (date | None, True, False, True, False),
    (datetime, True, False, False, False),
    (datetime | None, True, False, True, False),
    (dict[str, _HintNestedModel] | None, False, False, True, False),
    (dict[str, int], False, False, False, False),
    (dict[str, int] | None, False, False, True, False),
    (float, False, True, False, False),
    (float | None, False, True, True, False),
    (int, False, True, False, False),
    (int | None, False, True, True, False),
    (int | str | None, False, True, True, False),
    (list[_HintNestedModel], False, False, False, False),
    (list[_HintNestedModel] | None, False, False, True, False),
    (list[int], False, False, False, False),
    (list[str], False, False, False, False),
    (list[str] | None, False, False, True, False),
    (object, False, False, False, False),
    (set[int], False, False, False, False),
    (str, False, False, False, False),
    (str | None, False, False, True, False),
    (tuple[int, ...], False, False, False, False),
)


@pytest.mark.parametrize(
    ("type_hint", "expected_date", "_n", "_o", "_p"),
    _CLASSIFICATION_CASES,
)
def test_is_date_type_hint(
    type_hint: object,
    expected_date: bool,
    _n: bool,
    _o: bool,
    _p: bool,
) -> None:
    """is_date_type_hint should detect date/datetime after Optional/Annotated unwrap."""
    assert is_date_type_hint(type_hint) is expected_date


@pytest.mark.parametrize(
    "case",
    SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in SUPPORTED_TYPE_CASES],
)
def test_is_date_type_hint_supported_registry(case: SupportedTypeCase) -> None:
    """is_date_type_hint should match each SupportedTypeCase.is_date flag."""
    assert is_date_type_hint(case.python_type) is case.is_date


@pytest.mark.parametrize(
    "case",
    SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in SUPPORTED_TYPE_CASES],
)
def test_is_numeric_type_hint_supported_registry(case: SupportedTypeCase) -> None:
    """is_numeric_type_hint should match each SupportedTypeCase.is_numeric flag."""
    assert is_numeric_type_hint(case.python_type) is case.is_numeric


@pytest.mark.parametrize(
    "case",
    SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in SUPPORTED_TYPE_CASES],
)
def test_is_optional_type_hint_supported_registry(case: SupportedTypeCase) -> None:
    """is_optional_type_hint should match each SupportedTypeCase.is_optional flag."""
    assert is_optional_type_hint(case.python_type) is case.is_optional


@pytest.mark.parametrize(
    "case",
    SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in SUPPORTED_TYPE_CASES],
)
def test_is_pydantic_type_hint_supported_registry(case: SupportedTypeCase) -> None:
    """is_pydantic_type_hint should match each SupportedTypeCase.is_pydantic flag."""
    assert is_pydantic_type_hint(case.python_type) is case.is_pydantic


@pytest.mark.parametrize(
    "case",
    SUPPORTED_TYPE_CASES,
    ids=[case.field_name for case in SUPPORTED_TYPE_CASES],
)
def test_is_dataclass_type_hint_supported_registry(case: SupportedTypeCase) -> None:
    """is_dataclass_type_hint should match each SupportedTypeCase.is_dataclass flag."""
    assert is_dataclass_type_hint(case.python_type) is case.is_dataclass


@pytest.mark.parametrize(
    ("type_hint", "_d", "expected_numeric", "_o", "_p"),
    _CLASSIFICATION_CASES,
)
def test_is_numeric_type_hint(
    type_hint: object,
    _d: bool,
    expected_numeric: bool,
    _o: bool,
    _p: bool,
) -> None:
    """is_numeric_type_hint should detect numeric scalars and reject bool/date/str."""
    assert is_numeric_type_hint(type_hint) is expected_numeric


@pytest.mark.parametrize(
    ("type_hint", "_d", "_n", "expected_optional", "_p"),
    _CLASSIFICATION_CASES,
)
def test_is_optional_type_hint(
    type_hint: object,
    _d: bool,
    _n: bool,
    expected_optional: bool,
    _p: bool,
) -> None:
    """is_optional_type_hint should detect None-inclusive unions after Annotated unwrap."""
    assert is_optional_type_hint(type_hint) is expected_optional


@pytest.mark.parametrize(
    ("type_hint", "_d", "_n", "_o", "expected_pydantic"),
    _CLASSIFICATION_CASES,
)
def test_is_pydantic_type_hint(
    type_hint: object,
    _d: bool,
    _n: bool,
    _o: bool,
    expected_pydantic: bool,
) -> None:
    """is_pydantic_type_hint should detect BaseModel classes after unwrap."""
    assert is_pydantic_type_hint(type_hint) is expected_pydantic


@pytest.mark.parametrize(
    ("python_type", "expected"),
    [
        pytest.param(Annotated[_HintNestedModel, "x"], False, id="annotated-model"),
        pytest.param(Annotated[str, "x"], False, id="annotated-str"),
        pytest.param(BaseModel, True, id="base-model"),
        pytest.param(Decimal, False, id="decimal"),
        pytest.param(None, False, id="none"),
        pytest.param(_HintExampleModel, True, id="example-model"),
        pytest.param(_HintExampleModel | None, False, id="optional-model-union"),
        pytest.param(_HintNestedModel, True, id="nested-model"),
        pytest.param(bool, False, id="bool"),
        pytest.param(date, False, id="date"),
        pytest.param(datetime, False, id="datetime"),
        pytest.param(dict[str, int], False, id="dict"),
        pytest.param(int, False, id="int"),
        pytest.param(list[str], False, id="list-str"),
        pytest.param(object(), False, id="object-instance"),
        pytest.param(str, False, id="str"),
        pytest.param(type, False, id="builtin-type"),
        pytest.param("not-a-type", False, id="string-literal"),
    ],
)
def test_is_pydantic_model_type(python_type: object, expected: bool) -> None:
    """is_pydantic_model_type should detect BaseModel subclasses only (no unwrap)."""
    assert is_pydantic_model_type(python_type) is expected


@pytest.mark.parametrize(
    ("python_type", "expected"),
    [
        pytest.param(Annotated[SupportedStdDataclass, "x"], False, id="annotated"),
        pytest.param(SupportedPydanticDataclass, True, id="pydantic-dataclass"),
        pytest.param(SupportedStdDataclass, True, id="std-dataclass"),
        pytest.param(SupportedStdDataclass | None, False, id="optional-union"),
        pytest.param(SupportedStdDataclass(), False, id="instance"),
        pytest.param(BaseModel, False, id="base-model"),
        pytest.param(_HintNestedModel, False, id="nested-model"),
        pytest.param(int, False, id="int"),
        pytest.param(list[SupportedStdDataclass], False, id="list-dataclass"),
        pytest.param(str, False, id="str"),
    ],
)
def test_is_dataclass_type(python_type: object, expected: bool) -> None:
    """is_dataclass_type should detect dataclass classes only (no unwrap)."""
    assert is_dataclass_type(python_type) is expected


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        pytest.param(Annotated[SupportedStdDataclass, "x"], True, id="annotated"),
        pytest.param(SupportedPydanticDataclass, True, id="pydantic-dataclass"),
        pytest.param(SupportedStdDataclass, True, id="std-dataclass"),
        pytest.param(SupportedStdDataclass | None, True, id="optional"),
        pytest.param(BaseModel, False, id="base-model"),
        pytest.param(_HintNestedModel, False, id="nested-model"),
        pytest.param(int, False, id="int"),
        pytest.param(list[SupportedStdDataclass], False, id="list-dataclass"),
    ],
)
def test_is_dataclass_type_hint(type_hint: object, expected: bool) -> None:
    """is_dataclass_type_hint should detect dataclass classes after unwrap."""
    assert is_dataclass_type_hint(type_hint) is expected


@pytest.mark.parametrize(
    ("type_hint", "marker", "expected"),
    [
        pytest.param(
            Annotated[str, _MarkerParent],
            _MarkerParent,
            True,
            id="exact-parent",
        ),
        pytest.param(
            Annotated[str, _MarkerChild],
            _MarkerParent,
            True,
            id="child-matches-parent",
        ),
        pytest.param(
            Annotated[str, _MarkerGrandchild],
            _MarkerParent,
            True,
            id="grandchild-matches-parent",
        ),
        pytest.param(
            Annotated[str, _MarkerGrandchild],
            _MarkerChild,
            True,
            id="grandchild-matches-child",
        ),
        pytest.param(
            Annotated[str, _MarkerParent],
            _MarkerChild,
            False,
            id="parent-does-not-match-child",
        ),
        pytest.param(
            Annotated[str, _MarkerChild],
            _MarkerOther,
            False,
            id="unrelated-marker",
        ),
        pytest.param(
            Annotated[str | None, _MarkerParent] | None,
            _MarkerParent,
            True,
            id="union-wrapped-annotated",
        ),
        pytest.param(
            Optional[Annotated[str | None, _MarkerChild]],  # noqa: UP045
            _MarkerParent,
            True,
            id="optional-annotated-child",
        ),
        pytest.param(
            Annotated[Mapping[str, float] | None, _MarkerParent],
            _MarkerParent,
            True,
            id="annotated-optional-mapping",
        ),
        pytest.param(
            Annotated[dict[str, float] | None, _MarkerChild],
            _MarkerParent,
            True,
            id="annotated-optional-dict-child",
        ),
        pytest.param(
            Annotated[str, _MarkerParent, _MarkerOther],
            _MarkerParent,
            True,
            id="multi-marker-first",
        ),
        pytest.param(
            Annotated[str, _MarkerParent, _MarkerOther],
            _MarkerOther,
            True,
            id="multi-marker-second",
        ),
        pytest.param(
            Annotated[str | None, _MarkerParent, _MarkerChild, _MarkerOther],
            _MarkerChild,
            True,
            id="multi-marker-middle",
        ),
        pytest.param(
            Annotated[str, "other"],
            _MarkerParent,
            False,
            id="string-meta-not-marker",
        ),
        pytest.param(
            Annotated[str, 123],
            _MarkerParent,
            False,
            id="int-meta-not-marker",
        ),
        pytest.param(str | None, _MarkerParent, False, id="optional-str-no-marker"),
        pytest.param(str, _MarkerParent, False, id="bare-str"),
        pytest.param(dict[str, float], _MarkerParent, False, id="bare-dict"),
        pytest.param(int | None, _MarkerParent, False, id="optional-int-no-marker"),
        pytest.param(
            Annotated[str, _MarkerOther],
            _MarkerParent,
            False,
            id="wrong-marker",
        ),
        pytest.param(
            _HintExampleModel,
            _MarkerParent,
            False,
            id="pydantic-model-no-marker",
        ),
        pytest.param(
            Union[Annotated[str, _MarkerParent], int],  # noqa: UP007
            _MarkerParent,
            True,
            id="union-branch-with-marker",
        ),
        pytest.param(
            Union[Annotated[str, _MarkerOther], int],  # noqa: UP007
            _MarkerParent,
            False,
            id="union-branch-without-marker",
        ),
        pytest.param(
            Annotated[list[str], _MarkerParent] | None,
            _MarkerParent,
            True,
            id="optional-annotated-list",
        ),
        pytest.param(
            None | Annotated[str, _MarkerChild],
            _MarkerParent,
            True,
            id="none-first-annotated-child",
        ),
        # Shapes covering subclass markers and union-wrapped Annotated metadata
        pytest.param(
            Annotated[str, _MarkerChild],
            _MarkerChild,
            True,
            id="exact-child-marker",
        ),
        pytest.param(
            Annotated[str | None, _MarkerChild] | None,
            _MarkerChild,
            True,
            id="union-wrapped-child-marker",
        ),
        pytest.param(
            Annotated[Mapping[str, float] | None, _MarkerChild],
            _MarkerChild,
            True,
            id="optional-mapping-child-marker",
        ),
        pytest.param(
            str | None,
            _MarkerChild,
            False,
            id="optional-str-no-child-marker",
        ),
        pytest.param(
            Annotated[str, _MarkerChild],
            _MarkerOther,
            False,
            id="child-vs-unrelated-marker",
        ),
        pytest.param(
            Annotated[str, _MarkerChild],
            _MarkerParent,
            True,
            id="child-recognized-as-parent",
        ),
        pytest.param(
            Annotated[list[_HintNestedModel] | None, _MarkerParent] | None,
            _MarkerParent,
            True,
            id="optional-annotated-optional-list-marker",
        ),
        pytest.param(
            Union[int, Annotated[str, _MarkerParent], str | None],  # noqa: UP007
            _MarkerParent,
            True,
            id="three-way-union-middle-branch-marker",
        ),
        pytest.param(
            Union[int, str | None],  # noqa: UP007
            _MarkerParent,
            False,
            id="three-way-union-no-marker",
        ),
    ],
)
def test_is_type_hint_with_marker(
    type_hint: object, marker: type, expected: bool
) -> None:
    """is_type_hint_with_marker should detect Annotated metadata markers across wrappers."""
    assert is_type_hint_with_marker(type_hint, marker) is expected


@freeze_time("2020-01-01")
def test_is_date_type_hint_freezetime() -> None:
    """is_date_type_hint should still work when freezegun patches datetime/date."""
    assert is_date_type_hint(date) is True
    assert is_date_type_hint(datetime) is True
    assert is_date_type_hint(_AnnotatedDateLike) is True
    assert is_date_type_hint(_AnnotatedDateLikeNullable) is True
    assert is_date_type_hint(_AnnotatedDatetimeLike) is True
    assert is_date_type_hint(int) is False
    assert is_date_type_hint(str | None) is False


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        pytest.param(123, False, id="plain-int-value"),
        pytest.param(Annotated[int, "not-a-type"], False, id="annotated-non-type-meta"),
        pytest.param(dict, False, id="bare-dict-type"),
        pytest.param(list, False, id="bare-list-type"),
        pytest.param(object(), False, id="object-instance"),
        pytest.param("plain-string", False, id="plain-string"),
    ],
)
def test_is_date_type_hint_non_type_inputs(type_hint: object, expected: bool) -> None:
    """is_date_type_hint should return False for non-type / non-date inputs."""
    assert is_date_type_hint(type_hint) is expected


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        pytest.param(123, False, id="plain-int-value"),
        pytest.param(True, False, id="bool-value"),
        pytest.param(list, False, id="bare-list-type"),
        pytest.param(object(), False, id="object-instance"),
        pytest.param("plain-string", False, id="plain-string"),
    ],
)
def test_is_numeric_type_hint_non_type_inputs(
    type_hint: object, expected: bool
) -> None:
    """is_numeric_type_hint should return False for non-type inputs."""
    assert is_numeric_type_hint(type_hint) is expected


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        pytest.param(123, False, id="plain-int-value"),
        pytest.param(Annotated[list[int | None], "x"], False, id="annotated-list-opt"),
        pytest.param(
            Annotated[int | str, "x"],
            False,
            id="annotated-union-no-none",
        ),
        pytest.param(Mapping[str, date | None], False, id="mapping-optional-value"),
        pytest.param(None, False, id="none"),
        pytest.param(Union[int, str], False, id="union-without-none"),  # noqa: UP007
        pytest.param(dict[str, int | None], False, id="dict-with-optional-value"),
        pytest.param(list[int | None], False, id="list-with-optional-element"),
        pytest.param(set[str | None], False, id="set-optional-element"),
        pytest.param(tuple[int | None, ...], False, id="tuple-optional-element"),
        pytest.param("plain-string", False, id="plain-string"),
    ],
)
def test_is_optional_type_hint_nested_none_is_not_optional(
    type_hint: object, expected: bool
) -> None:
    """None inside generic args should not make the outer type optional."""
    assert is_optional_type_hint(type_hint) is expected


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        pytest.param(Annotated[bool, "x"], False, id="annotated-bool"),
        pytest.param(
            Annotated[complex | None, "x"], True, id="annotated-optional-complex"
        ),
        pytest.param(bool, False, id="bool"),
        pytest.param(bool | None, False, id="optional-bool"),
        pytest.param(complex, True, id="complex"),
    ],
)
def test_is_numeric_type_hint_bool_and_complex(
    type_hint: object, expected: bool
) -> None:
    """Bool must stay non-numeric; other numbers.Number subclasses stay numeric."""
    assert is_numeric_type_hint(type_hint) is expected


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        pytest.param(
            Annotated[_CustomDatetime, "x"], True, id="annotated-custom-datetime"
        ),
        pytest.param(_CustomDate, True, id="custom-date-subclass"),
        pytest.param(_CustomDate | None, True, id="optional-custom-date"),
        pytest.param(_CustomDatetime, True, id="custom-datetime-subclass"),
        pytest.param(list[_CustomDate], False, id="list-of-custom-date"),
    ],
)
def test_is_date_type_hint_subclasses(type_hint: object, expected: bool) -> None:
    """Custom date/datetime subclasses should count as dates via issubclass."""
    assert is_date_type_hint(type_hint) is expected


@pytest.mark.parametrize(
    ("type_hint", "expected"),
    [
        pytest.param(
            Annotated[Optional[_HintExampleModel], "x"],  # noqa: UP045
            True,
            id="annotated-optional-model",
        ),
        pytest.param(
            Annotated[Union[_HintExampleModel, None], "x"],  # noqa: UP007
            True,
            id="annotated-typing-union-model",
        ),
        pytest.param(
            Annotated[_HintExampleModel | None, "x"],
            True,
            id="annotated-pep604-model",
        ),
        pytest.param(
            Optional[Annotated[_HintNestedModel | None, "x"]],  # noqa: UP045
            True,
            id="optional-annotated-optional-model",
        ),
        pytest.param(
            Optional[_HintNestedModel],  # noqa: UP045
            True,
            id="optional-model",
        ),
        pytest.param(
            Union[_HintNestedModel, None],  # noqa: UP007
            True,
            id="typing-union-model-none",
        ),
        pytest.param(
            Union[_HintNestedModel, int],  # noqa: UP007
            False,
            id="typing-union-model-int-no-unwrap",
        ),
        pytest.param(
            _HintNestedModel | None,
            True,
            id="pep604-model-none",
        ),
    ],
)
def test_is_pydantic_type_hint_nested_wrappers(
    type_hint: object, expected: bool
) -> None:
    """is_pydantic_type_hint should unwrap nested Optional/Annotated model wrappers."""
    assert is_pydantic_type_hint(type_hint) is expected
