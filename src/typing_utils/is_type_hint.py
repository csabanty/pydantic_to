"""Helpers that classify Python/Pydantic type hints."""

from __future__ import annotations

import numbers
from datetime import date
from decimal import Decimal
from functools import lru_cache
from logging import getLogger
from types import UnionType
from typing import Annotated, Any, Union, get_args, get_origin

from pydantic import (
    AwareDatetime,
    FutureDate,
    FutureDatetime,
    NaiveDatetime,
    PastDate,
    PastDatetime,
)

from typing_utils.get_type_hint import get_type_from_type_hint
from typing_utils.is_python_type import (
    is_any_type,
    is_bool_type,
    is_bytes_type,
    is_callable_type,
    is_complex_type,
    is_dataclass_type,
    is_date_type,
    is_datetime_type,
    is_decimal_type,
    is_dict_type,
    is_float_type,
    is_int_type,
    is_list_type,
    is_pydantic_model_type,
    is_set_type,
    is_str_type,
    is_url_type,
)

_LOG = getLogger(__name__)


def _base_type_is_date(base_type: Any) -> bool:
    """Return True when base_type is a Python date-like scalar.

    Examples:
        _base_type_is_date(date) -> True
        _base_type_is_date(datetime) -> True  # datetime subclasses date
        _base_type_is_date(AwareDatetime) -> True  # Pydantic marker class, not a datetime subclass
        _base_type_is_date(FutureDate) -> True  # Pydantic marker class, not a date subclass
        _base_type_is_date(FutureDatetime) -> True  # Pydantic marker class, not a datetime subclass
        _base_type_is_date(int) -> False
        _base_type_is_date(Annotated[date, 'x']) -> False  # not unwrapped here
        _base_type_is_date(list[str]) -> False
    """
    _LOG.debug("_base_type_is_date called.", extra={"base_type": base_type})

    # Pydantic marker classes used as types; they are not date/datetime subclasses.
    if base_type in {
        AwareDatetime,
        FutureDate,
        FutureDatetime,
        NaiveDatetime,
        PastDate,
        PastDatetime,
    }:
        return True

    # this previously was:
    #   return (base_type is date) or (base_type is datetime)
    #
    # the code above broke integration tests when I changed a field from `date` to `Annotated[date, BeforeValidator(_parse_date)]`
    # freeze time or lru_cache were also possibly related.
    #
    # Note: datetime is a subclass of date, so issubclass(datetime, date) is True.
    try:
        return issubclass(base_type, date)
    except TypeError:
        # issubclass() only accepts classes. These raise TypeError and we treat as "not a date":
        #   issubclass(Annotated[date, 'x'], date)  # typing construct, not a class
        #   issubclass(list[date], date)            # generic alias, not a class
        #   issubclass(date | None, date)           # union, not a class
        #   issubclass("date", date)                # string
        #   issubclass(date(2020, 1, 1), date)      # instance, not the class itself
        _LOG.debug(
            "issubclass of date threw a TypeError.", extra={"base_type": base_type}
        )
        return False


def _base_type_is_numeric(base_type: Any) -> bool:
    """Return True when base_type is a supported numeric scalar.

    Examples:
        _base_type_is_numeric(int) -> True
        _base_type_is_numeric(float) -> True
        _base_type_is_numeric(Decimal) -> True
        _base_type_is_numeric(bool) -> False  # bool subclasses int; excluded intentionally
        _base_type_is_numeric(str) -> False
        _base_type_is_numeric(date) -> False
    """
    _LOG.debug("_base_type_is_numeric called.", extra={"base_type": base_type})

    # Exclude bool, even though bool is a subclass of int in Python.
    if base_type is bool:
        return False
    if base_type is Decimal:
        return True
    try:
        return issubclass(base_type, numbers.Number)
    except TypeError:
        # Python 3.10: isinstance(list[int], type) is True for GenericAlias, but issubclass rejects it.
        return False


@lru_cache(maxsize=500)
def is_date_type_hint(type_hint: Any) -> bool:
    """Return True if the unwrapped base type is a date or datetime base.

    Unwraps Optional/Union/Annotated and detects Python date/datetime type.

    Examples:
        is_date_type_hint(date) -> True
        is_date_type_hint(datetime) -> True
        is_date_type_hint(date | None) -> True
        is_date_type_hint(Annotated[date, BeforeValidator(...)]) -> True
        is_date_type_hint(Annotated[date | None, 'x']) -> True
        is_date_type_hint(int) -> False
        is_date_type_hint(str | None) -> False
        is_date_type_hint(list[date]) -> False  # container, not a date scalar
    """
    result = _base_type_is_date(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_date_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result


@lru_cache(maxsize=500)
def is_numeric_type_hint(type_hint: Any) -> bool:
    """Return True if the unwrapped base type is a numeric type (int/float/Decimal).

    Unwraps Optional/Union/Annotated and detects Python numeric families:
    - issubclass(Number) covers int and float (and Pydantic numeric subtypes)
    - explicit Decimal inclusion

    Examples:
        is_numeric_type_hint(int) -> True
        is_numeric_type_hint(float | None) -> True
        is_numeric_type_hint(Decimal) -> True
        is_numeric_type_hint(Annotated[int, Field(ge=0)]) -> True
        is_numeric_type_hint(bool) -> False
        is_numeric_type_hint(str) -> False
        is_numeric_type_hint(date) -> False
        is_numeric_type_hint(list[int]) -> False
    """
    result = _base_type_is_numeric(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_numeric_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result


@lru_cache(maxsize=500)
def is_optional_type_hint(type_hint: object) -> bool:
    """Return True if the type includes None at the top Annotated/Union layer.

    This unwraps Annotated so cases like Annotated[int | None, ...] are correctly
    detected as optional. Non-union origins (list/dict/etc) are never optional even
    when their type args include None-ish values deeper inside.

    Examples:
        is_optional_type_hint(int | None) -> True
        is_optional_type_hint(Optional[str]) -> True
        is_optional_type_hint(Annotated[str | None, 'x']) -> True
        is_optional_type_hint(Annotated[list[int], 'x'] | None) -> True
        is_optional_type_hint(None | Annotated[int, 'x']) -> True
        is_optional_type_hint(str) -> False
        is_optional_type_hint(list[str]) -> False
        is_optional_type_hint(list[int | None]) -> False  # None is inside the list arg
        is_optional_type_hint(Annotated[str, 'x']) -> False
        is_optional_type_hint(Union[int, str]) -> False  # no None member
    """
    current: object = type_hint

    while True:
        origin = get_origin(current)
        if origin is None:
            # Plain types with no wrapping are never optional by themselves.
            # e.g. int, str, or class User(BaseModel): ... -> False
            return False

        # Annotated only adds metadata; peel it off and keep checking the inner type.
        # e.g. Annotated[str | None, 'x'] -> keep checking str | None (optional)
        # e.g. Annotated[str, 'x'] -> keep checking str (not optional)
        if origin is Annotated:
            args = get_args(current)
            current = args[0] if args else current
            continue

        # Optional means one branch of the union is literally None.
        # e.g. int | None -> True; Optional[str] -> True; Union[int, str] -> False
        if origin in {Union, UnionType}:
            args = get_args(current)
            return bool(args and any(arg is type(None) for arg in args))

        # Containers are not optional fields even if an inner arg allows None.
        # e.g. list[int | None] -> False (it is a list, not "maybe missing")
        # e.g. dict[str, str | None] -> False
        return False

    # throw an error despite a non-breaking "while True" to satisfy IDEs
    raise ValueError(
        f"is_optional_type_hint exhausted without returning for type_hint={type_hint!r}"
    )


@lru_cache(maxsize=500)
def is_dataclass_type_hint(type_hint: Any) -> bool:
    """Return True if the type is a dataclass class after unwrapping.

    Unwraps Optional/Union/Annotated and then checks the concrete base type.
    Covers stdlib and Pydantic dataclasses.

    Examples:
        is_dataclass_type_hint(SomeDataclass) -> True
        is_dataclass_type_hint(SomeDataclass | None) -> True
        is_dataclass_type_hint(Annotated[SomeDataclass, 'x']) -> True
        is_dataclass_type_hint(int) -> False
        is_dataclass_type_hint(list[SomeDataclass]) -> False  # container, not a dataclass field type
    """
    result = is_dataclass_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_dataclass_type_hint called.",
        extra={"type_hint": type_hint, "result": result},
    )
    return result


@lru_cache(maxsize=500)
def is_pydantic_type_hint(type_hint: Any) -> bool:
    """Return True if the type is a Pydantic BaseModel class after unwrapping.

    Unwraps Optional/Union/Annotated and then checks the concrete base type.

    Examples:
        is_pydantic_type_hint(SomeModel) -> True
        is_pydantic_type_hint(SomeModel | None) -> True
        is_pydantic_type_hint(Annotated[SomeModel, 'x']) -> True
        is_pydantic_type_hint(Annotated[SomeModel | None, 'x']) -> True
        is_pydantic_type_hint(BaseModel) -> True
        is_pydantic_type_hint(int) -> False
        is_pydantic_type_hint(list[SomeModel]) -> False  # container, not a model field type
        is_pydantic_type_hint(Union[int, SomeModel]) -> False  # multi-member non-optional union kept intact
    """
    result = is_pydantic_model_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_pydantic_type_hint called.",
        extra={"type_hint": type_hint, "result": result},
    )
    return result


def is_type_hint_with_marker(type_hint: object, marker: type) -> bool:
    """Return True if type_hint carries marker as Annotated metadata.

    A marker is a plain class used only as Annotated metadata for tooling,
    not as a runtime value type.

    Examples:
        is_type_hint_with_marker(
            Annotated[str, PydanticToElasticBigTextField],
            PydanticToElasticBigTextField,
        ) -> True
        is_type_hint_with_marker(
            Annotated[str | None, PydanticToElasticBigTextField] | None,
            PydanticToElasticBigTextField,
        ) -> True
            # Union-wrapped Annotated, e.g. User.bio: Annotated[str | None, ...] | None
        is_type_hint_with_marker(
            Annotated[Mapping[str, float] | None, PydanticToElasticFlattenedDictField],
            PydanticToElasticFlattenedDictField,
        ) -> True
        is_type_hint_with_marker(str | None, PydanticToElasticBigTextField) -> False
        is_type_hint_with_marker(
            Annotated[str, PydanticToElasticBigTextField],
            PydanticToElasticFlattenedDictField,
        ) -> False
        is_type_hint_with_marker(
            Annotated[str, CustomBigTextField],
            PydanticToElasticBigTextField,
        ) -> True
            # CustomBigTextField subclasses PydanticToElasticBigTextField
        is_type_hint_with_marker(
            Annotated[str, 'other'],
            PydanticToElasticBigTextField,
        ) -> False
    """
    origin = get_origin(type_hint)

    # Annotated[value_type, Marker, ...]: the Marker is metadata after the first arg.
    # e.g. Annotated[str, PydanticToElasticBigTextField] -> args are (str, PydanticToElasticBigTextField);
    # we scan from index 1
    if origin is Annotated:
        return any(
            arg is marker or (isinstance(arg, type) and issubclass(arg, marker))
            for arg in get_args(type_hint)[1:]
        )

    # For unions, the marker may sit on only one branch — check each side.
    # e.g. Annotated[str, PydanticToElasticBigTextField] | None -> True (marker is on the Annotated side)
    if origin in {Union, UnionType}:
        return any(is_type_hint_with_marker(arg, marker) for arg in get_args(type_hint))

    return False


@lru_cache(maxsize=500)
def is_any_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is typing.Any.

    Examples:
        is_any_type_hint(Any) -> True
        is_any_type_hint(Any | None) -> True
        is_any_type_hint(Annotated[Any, 'x']) -> True
        is_any_type_hint(str) -> False
    """
    result = is_any_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_any_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result


@lru_cache(maxsize=500)
def is_bool_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is bool.

    Examples:
        is_bool_type_hint(bool) -> True
        is_bool_type_hint(bool | None) -> True
        is_bool_type_hint(Annotated[bool, 'x']) -> True
        is_bool_type_hint(int) -> False
    """
    result = is_bool_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_bool_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result


@lru_cache(maxsize=500)
def is_bytes_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is bytes.

    Examples:
        is_bytes_type_hint(bytes) -> True
        is_bytes_type_hint(bytes | None) -> True
        is_bytes_type_hint(Annotated[bytes, 'x']) -> True
        is_bytes_type_hint(str) -> False
    """
    result = is_bytes_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_bytes_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result


@lru_cache(maxsize=500)
def is_callable_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is Callable.

    Examples:
        is_callable_type_hint(Callable[[int], str]) -> True
        is_callable_type_hint(Callable[[int], str] | None) -> True
        is_callable_type_hint(Annotated[Callable[..., object], 'x']) -> True
        is_callable_type_hint(str) -> False
    """
    result = is_callable_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_callable_type_hint called.",
        extra={"type_hint": type_hint, "result": result},
    )
    return result


@lru_cache(maxsize=500)
def is_complex_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is complex.

    Examples:
        is_complex_type_hint(complex) -> True
        is_complex_type_hint(complex | None) -> True
        is_complex_type_hint(Annotated[complex, 'x']) -> True
        is_complex_type_hint(float) -> False
    """
    result = is_complex_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_complex_type_hint called.",
        extra={"type_hint": type_hint, "result": result},
    )
    return result


@lru_cache(maxsize=500)
def is_date_only_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is date, FutureDate, or PastDate.

    Named is_date_only_type_hint to avoid colliding with is_date_type_hint, which also
    treats datetime subclasses as dates.

    Examples:
        is_date_only_type_hint(date) -> True
        is_date_only_type_hint(FutureDate) -> True
        is_date_only_type_hint(PastDate) -> True
        is_date_only_type_hint(date | None) -> True
        is_date_only_type_hint(Annotated[date, 'x']) -> True
        is_date_only_type_hint(datetime) -> False
    """
    result = is_date_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_date_only_type_hint called.",
        extra={"type_hint": type_hint, "result": result},
    )
    return result


@lru_cache(maxsize=500)
def is_datetime_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is datetime or a datetime marker.

    Examples:
        is_datetime_type_hint(datetime) -> True
        is_datetime_type_hint(AwareDatetime | None) -> True
        is_datetime_type_hint(FutureDatetime) -> True
        is_datetime_type_hint(Annotated[datetime, 'x']) -> True
        is_datetime_type_hint(date) -> False
    """
    result = is_datetime_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_datetime_type_hint called.",
        extra={"type_hint": type_hint, "result": result},
    )
    return result


@lru_cache(maxsize=500)
def is_decimal_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is Decimal or Fraction.

    Examples:
        is_decimal_type_hint(Decimal) -> True
        is_decimal_type_hint(Fraction) -> True
        is_decimal_type_hint(Decimal | None) -> True
        is_decimal_type_hint(Annotated[Decimal, 'x']) -> True
        is_decimal_type_hint(float) -> False
    """
    result = is_decimal_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_decimal_type_hint called.",
        extra={"type_hint": type_hint, "result": result},
    )
    return result


@lru_cache(maxsize=500)
def is_dict_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is dict/Mapping/Counter-like.

    Examples:
        is_dict_type_hint(dict[str, int]) -> True
        is_dict_type_hint(Counter[str] | None) -> True
        is_dict_type_hint(Annotated[Mapping[str, float], 'x']) -> True
        is_dict_type_hint(list[str]) -> False
    """
    result = is_dict_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_dict_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result


@lru_cache(maxsize=500)
def is_float_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is float.

    Examples:
        is_float_type_hint(float) -> True
        is_float_type_hint(float | None) -> True
        is_float_type_hint(Annotated[float, 'x']) -> True
        is_float_type_hint(int) -> False
    """
    result = is_float_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_float_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result


@lru_cache(maxsize=500)
def is_int_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is an int (excluding bool).

    Examples:
        is_int_type_hint(int) -> True
        is_int_type_hint(int | None) -> True
        is_int_type_hint(Annotated[int, 'x']) -> True
        is_int_type_hint(bool) -> False
    """
    result = is_int_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_int_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result


@lru_cache(maxsize=500)
def is_list_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is list/deque or list/deque[T].

    Examples:
        is_list_type_hint(list[str]) -> True
        is_list_type_hint(deque[int] | None) -> True
        is_list_type_hint(Annotated[list[str], 'x']) -> True
        is_list_type_hint(set[int]) -> False
    """
    result = is_list_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_list_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result


@lru_cache(maxsize=500)
def is_set_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is set/frozenset or set/frozenset[T].

    Examples:
        is_set_type_hint(set[int]) -> True
        is_set_type_hint(frozenset[str] | None) -> True
        is_set_type_hint(Annotated[set[str], 'x']) -> True
        is_set_type_hint(list[str]) -> False
    """
    result = is_set_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_set_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result


@lru_cache(maxsize=500)
def is_str_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is str.

    Examples:
        is_str_type_hint(str) -> True
        is_str_type_hint(str | None) -> True
        is_str_type_hint(Annotated[str, 'x']) -> True
        is_str_type_hint(bytes) -> False
    """
    result = is_str_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_str_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result


@lru_cache(maxsize=500)
def is_url_type_hint(type_hint: object) -> bool:
    """Return True if the unwrapped base type is AnyUrl or an AnyUrl subclass.

    Examples:
        is_url_type_hint(AnyUrl) -> True
        is_url_type_hint(AmqpDsn | None) -> True
        is_url_type_hint(Annotated[AnyHttpUrl, 'x']) -> True
        is_url_type_hint(str) -> False
    """
    result = is_url_type(get_type_from_type_hint(type_hint))
    _LOG.debug(
        "is_url_type_hint called.", extra={"type_hint": type_hint, "result": result}
    )
    return result
