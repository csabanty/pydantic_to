"""Helpers that classify concrete Python/Pydantic type objects (not wrapped hints).

These check the type after Optional/Annotated unwrap. Prefer the matching is_*_type_hint
helpers in is_type_hint when the input may still be wrapped. PtType.from_python_type
dispatches through these predicates.
"""

from __future__ import annotations

import os
from collections import Counter, deque
from collections.abc import Callable, Iterable, Mapping, MutableSequence, Sequence
from dataclasses import is_dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from enum import Enum
from fractions import Fraction
from ipaddress import (
    IPv4Address,
    IPv4Interface,
    IPv4Network,
    IPv6Address,
    IPv6Interface,
    IPv6Network,
)
from logging import getLogger
from pathlib import Path, PurePath
from re import Pattern
from typing import Any, Literal, TypeVar, get_origin
from uuid import UUID

from pydantic import (
    AnyUrl,
    AwareDatetime,
    BaseModel,
    FutureDate,
    FutureDatetime,
    IPvAnyAddress,
    IPvAnyInterface,
    IPvAnyNetwork,
    NaiveDatetime,
    PastDate,
    PastDatetime,
    RootModel,
    Secret,
    SecretBytes,
    SecretStr,
)

# typing.is_typeddict misses typing_extensions.TypedDict on Python < 3.12.
from typing_extensions import is_typeddict

try:
    # Private API; present since pydantic 2.10. Older 2.7–2.9 builds omit it.
    from pydantic.networks import _BaseMultiHostUrl as _BaseMultiHostUrl
except ImportError:

    class _BaseMultiHostUrl:  # type: ignore[no-redef]
        """Sentinel when pydantic.networks._BaseMultiHostUrl is unavailable."""


_LOG = getLogger(__name__)

# Exact origins only: do not use issubclass(Iterable) (Mapping/Set would match).
_LIST_TYPES: frozenset[type] = frozenset(
    {Iterable, MutableSequence, Sequence, deque, list}
)
_SET_TYPES: frozenset[type] = frozenset({frozenset, set})


def is_any_type(python_type: object) -> bool:
    """Return True when python_type is typing.Any.

    Examples:
        is_any_type(Any) -> True
        is_any_type(object) -> False
        is_any_type(Any | None) -> False  # still wrapped; use is_any_type_hint
    """
    _LOG.debug("is_any_type called.", extra={"python_type": python_type})
    return python_type is Any


def is_bool_type(python_type: object) -> bool:
    """Return True when python_type is exactly bool.

    Examples:
        is_bool_type(bool) -> True
        is_bool_type(int) -> False
        is_bool_type(bool | None) -> False  # still wrapped; use is_bool_type_hint
    """
    _LOG.debug("is_bool_type called.", extra={"python_type": python_type})
    return python_type is bool


def is_bytes_type(python_type: object) -> bool:
    """Return True when python_type is exactly bytes.

    Examples:
        is_bytes_type(bytes) -> True
        is_bytes_type(bytearray) -> False
        is_bytes_type(Annotated[bytes, 'x']) -> False  # still wrapped; use is_bytes_type_hint
    """
    _LOG.debug("is_bytes_type called.", extra={"python_type": python_type})
    return python_type is bytes


def is_callable_type(python_type: object) -> bool:
    """Return True when python_type is Callable or a Callable[...] alias.

    Examples:
        is_callable_type(Callable) -> True
        is_callable_type(Callable[[int], str]) -> True
        is_callable_type(str) -> False
        is_callable_type(Callable[[int], str] | None) -> False  # still wrapped
    """
    _LOG.debug("is_callable_type called.", extra={"python_type": python_type})
    return python_type is Callable or get_origin(python_type) is Callable


def is_complex_type(python_type: object) -> bool:
    """Return True when python_type is exactly complex.

    Examples:
        is_complex_type(complex) -> True
        is_complex_type(float) -> False
        is_complex_type(complex | None) -> False  # still wrapped; use is_complex_type_hint
    """
    _LOG.debug("is_complex_type called.", extra={"python_type": python_type})
    return python_type is complex


def is_dataclass_type(python_type: object) -> bool:
    """Return True when python_type is a dataclass class (stdlib or Pydantic).

    This is the unwrapped/base-type check. Prefer is_dataclass_type_hint when the
    input may still be Optional/Annotated/Union-wrapped. Instances return False.

    Examples:
        is_dataclass_type(SomeDataclass) -> True
        is_dataclass_type(SomePydanticDataclass) -> True
        is_dataclass_type(SomeDataclass(value='x')) -> False
        is_dataclass_type(BaseModel) -> False
        is_dataclass_type(str) -> False
        is_dataclass_type(SomeDataclass | None) -> False  # still wrapped
    """
    _LOG.debug("is_dataclass_type called.", extra={"python_type": python_type})

    if not isinstance(python_type, type):
        return False

    return is_dataclass(python_type)


def is_date_type(python_type: object) -> bool:
    """Return True when python_type is datetime.date or a Pydantic date marker.

    Unlike is_date_type_hint (which treats datetime as date-like), this is the narrow
    PtType.DATE check. FutureDate/PastDate are Pydantic marker classes, not date subclasses.

    Examples:
        is_date_type(date) -> True
        is_date_type(FutureDate) -> True
        is_date_type(PastDate) -> True
        is_date_type(datetime) -> False
        is_date_type(AwareDatetime) -> False
        is_date_type(date | None) -> False  # still wrapped; use is_date_only_type_hint
    """
    _LOG.debug("is_date_type called.", extra={"python_type": python_type})
    return python_type is date or python_type is FutureDate or python_type is PastDate


def is_datetime_type(python_type: object) -> bool:
    """Return True when python_type is datetime or a Pydantic datetime marker.

    Covers datetime, AwareDatetime, FutureDatetime, NaiveDatetime, and PastDatetime.
    The Pydantic *Datetime markers are marker classes, not datetime subclasses.

    Examples:
        is_datetime_type(datetime) -> True
        is_datetime_type(AwareDatetime) -> True
        is_datetime_type(FutureDatetime) -> True
        is_datetime_type(NaiveDatetime) -> True
        is_datetime_type(PastDatetime) -> True
        is_datetime_type(date) -> False
        is_datetime_type(datetime | None) -> False  # still wrapped
    """
    _LOG.debug("is_datetime_type called.", extra={"python_type": python_type})
    return (
        python_type is datetime
        or python_type is AwareDatetime
        or python_type is FutureDatetime
        or python_type is NaiveDatetime
        or python_type is PastDatetime
    )


def is_decimal_type(python_type: object) -> bool:
    """Return True when python_type is Decimal or Fraction.

    Returning true for Fraction because it is an exact rational.

    Examples:
        is_decimal_type(Decimal) -> True
        is_decimal_type(Fraction) -> True
        is_decimal_type(float) -> False
        is_decimal_type(Decimal | None) -> False  # still wrapped
    """
    _LOG.debug("is_decimal_type called.", extra={"python_type": python_type})
    return python_type is Decimal or python_type is Fraction


def is_dict_type(python_type: object) -> bool:
    """Return True when python_type is dict, Mapping, Counter, or a Mapping alias.

    Counter is treated as a dict-like mapping (keys -> counts). TypedDict classes
    subclass dict but are excluded here; treat them as structured objects instead.

    Examples:
        is_dict_type(dict) -> True
        is_dict_type(dict[str, int]) -> True
        is_dict_type(Mapping[str, float]) -> True
        is_dict_type(Counter) -> True
        is_dict_type(Counter[str]) -> True
        is_dict_type(SomeTypedDict) -> False
        is_dict_type(list[str]) -> False
        is_dict_type(dict[str, int] | None) -> False  # still wrapped
    """
    _LOG.debug("is_dict_type called.", extra={"python_type": python_type})

    if is_typeddict(python_type):
        return False

    origin = get_origin(python_type)

    if python_type is dict or python_type is Counter or python_type is Mapping:
        return True

    if origin in {dict, Mapping, Counter}:
        return True

    if isinstance(origin, type) and issubclass(origin, Mapping):
        return True

    if isinstance(python_type, type) and python_type is not type:
        try:
            return issubclass(python_type, Mapping)
        except TypeError:
            return False

    return False


def is_enum_type(python_type: object) -> bool:
    """Return True when python_type is an Enum class (including concrete members' class).

    Examples:
        is_enum_type(Color) -> True  # class Color(str, Enum): ...
        is_enum_type(Enum) -> True
        is_enum_type(str) -> False
        is_enum_type(Color | None) -> False  # still wrapped
    """
    _LOG.debug("is_enum_type called.", extra={"python_type": python_type})

    if not isinstance(python_type, type):
        return False

    try:
        return issubclass(python_type, Enum)
    except TypeError:
        return False


def is_float_type(python_type: object) -> bool:
    """Return True when python_type is exactly float.

    Examples:
        is_float_type(float) -> True
        is_float_type(int) -> False
        is_float_type(float | None) -> False  # still wrapped
    """
    _LOG.debug("is_float_type called.", extra={"python_type": python_type})
    return python_type is float


def is_int_type(python_type: object) -> bool:
    """Return True when python_type is int or an int subclass, excluding bool.

    ByteSize and similar int subclasses return True. bool is excluded even though it
    subclasses int.

    Examples:
        is_int_type(int) -> True
        is_int_type(ByteSize) -> True
        is_int_type(bool) -> False
        is_int_type(int | None) -> False  # still wrapped; use is_int_type_hint
    """
    _LOG.debug("is_int_type called.", extra={"python_type": python_type})

    if python_type is int:
        return True

    if python_type is bool:
        return False

    if isinstance(python_type, type):
        try:
            return issubclass(python_type, int) and python_type is not bool
        except TypeError:
            return False

    return False


def is_ip_address_type(python_type: object) -> bool:
    """Return True for standard-library and Pydantic IP address types.

    Examples:
        is_ip_address_type(IPv4Address) -> True
        is_ip_address_type(IPv6Address) -> True
        is_ip_address_type(IPvAnyAddress) -> True
        is_ip_address_type(IPv4Network) -> False
        is_ip_address_type(str) -> False
    """
    _LOG.debug("is_ip_address_type called.", extra={"python_type": python_type})
    return python_type in {IPv4Address, IPv6Address, IPvAnyAddress}


def is_ip_interface_type(python_type: object) -> bool:
    """Return True for standard-library and Pydantic IP interface types.

    Examples:
        is_ip_interface_type(IPv4Interface) -> True
        is_ip_interface_type(IPv6Interface) -> True
        is_ip_interface_type(IPvAnyInterface) -> True
        is_ip_interface_type(IPv4Address) -> False
        is_ip_interface_type(str) -> False
    """
    _LOG.debug("is_ip_interface_type called.", extra={"python_type": python_type})
    return python_type in {IPv4Interface, IPv6Interface, IPvAnyInterface}


def is_ip_network_type(python_type: object) -> bool:
    """Return True for standard-library and Pydantic IP network types.

    Examples:
        is_ip_network_type(IPv4Network) -> True
        is_ip_network_type(IPv6Network) -> True
        is_ip_network_type(IPvAnyNetwork) -> True
        is_ip_network_type(IPv4Address) -> False
        is_ip_network_type(str) -> False
    """
    _LOG.debug("is_ip_network_type called.", extra={"python_type": python_type})
    return python_type in {IPv4Network, IPv6Network, IPvAnyNetwork}


def is_list_type(python_type: object) -> bool:
    """Return True when python_type is a list-like sequence origin or alias.

    Covers list, deque, Iterable, MutableSequence, and Sequence (bare or parameterized).
    set/frozenset are not lists; use is_set_type for those. Matches exact origins
    only so Mapping/Set (which are Iterable) do not classify as lists.

    Examples:
        is_list_type(list) -> True
        is_list_type(list[str]) -> True
        is_list_type(deque) -> True
        is_list_type(deque[str]) -> True
        is_list_type(Iterable[str]) -> True
        is_list_type(MutableSequence[int]) -> True
        is_list_type(Sequence[str]) -> True
        is_list_type(set[int]) -> False
        is_list_type(Mapping[str, int]) -> False
        is_list_type(list[str] | None) -> False  # still wrapped
    """
    _LOG.debug("is_list_type called.", extra={"python_type": python_type})
    origin = get_origin(python_type)
    return python_type in _LIST_TYPES or origin in _LIST_TYPES


def is_literal_type(python_type: object) -> bool:
    """Return True when python_type is a Literal[...] alias.

    Examples:
        is_literal_type(Literal['a', 'b']) -> True
        is_literal_type(Literal[1]) -> True
        is_literal_type(str) -> False
        is_literal_type(Literal['a'] | None) -> False  # still wrapped
    """
    _LOG.debug("is_literal_type called.", extra={"python_type": python_type})
    return get_origin(python_type) is Literal


def is_path_type(python_type: object) -> bool:
    """Return True when python_type is a filesystem path type or PathLike protocol.

    Covers Path, PurePath, and os.PathLike (bare or parameterized). DirectoryPath /
    FilePath / NewPath unwrap to Path via Annotated before this check runs.

    Examples:
        is_path_type(Path) -> True
        is_path_type(PurePath) -> True
        is_path_type(os.PathLike) -> True
        is_path_type(os.PathLike[str]) -> True
        is_path_type(str) -> False
        is_path_type(Path | None) -> False  # still wrapped
    """
    _LOG.debug("is_path_type called.", extra={"python_type": python_type})

    origin = get_origin(python_type)

    if python_type is Path or python_type is PurePath or python_type is os.PathLike:
        return True

    if origin is Path or origin is PurePath or origin is os.PathLike:
        return True

    if isinstance(python_type, type):
        try:
            return issubclass(python_type, PurePath) or issubclass(
                python_type, os.PathLike
            )
        except TypeError:
            return False

    return False


def is_pydantic_model_type(python_type: object) -> bool:
    """Return True when python_type is a Pydantic BaseModel class.

    RootModel is excluded: it always wraps a single root value and is treated as an
    opaque custom object for schema conversion (like NamedTuple), not a nested model.

    This is the unwrapped/base-type check. Prefer is_pydantic_type_hint when the
    input may still be Optional/Annotated/Union-wrapped.

    Examples:
        is_pydantic_model_type(BaseModel) -> True
        is_pydantic_model_type(SomeModel) -> True
        is_pydantic_model_type(RootModel[str]) -> False
        is_pydantic_model_type(str) -> False
        is_pydantic_model_type(list[str]) -> False
        is_pydantic_model_type(SomeModel | None) -> False  # still wrapped; use is_pydantic_type_hint
        is_pydantic_model_type(Annotated[SomeModel, 'x']) -> False  # still wrapped
    """
    _LOG.debug("is_pydantic_model_type called.", extra={"python_type": python_type})

    if not isinstance(python_type, type):
        return False

    try:
        if not issubclass(python_type, BaseModel):
            return False

        # RootModel subclasses BaseModel but is a single-value wrapper, not a nested object model.
        return not issubclass(python_type, RootModel)
    except TypeError:
        # Python 3.10: generic aliases like list[str] can pass isinstance(..., type) but fail issubclass.
        return False


def is_secret_type(python_type: object) -> bool:
    """Return True for Pydantic secret string, bytes, and generic values.

    Examples:
        is_secret_type(SecretStr) -> True
        is_secret_type(SecretBytes) -> True
        is_secret_type(Secret[str]) -> True
        is_secret_type(str) -> False
        is_secret_type(bytes) -> False
    """
    _LOG.debug("is_secret_type called.", extra={"python_type": python_type})
    origin = get_origin(python_type)
    return python_type in {SecretBytes, SecretStr} or origin is Secret


def is_serialized_str_type(python_type: object) -> bool:
    """Return True for non-str values represented as strings in JSON schemas.

    Examples:
        is_serialized_str_type(UUID) -> True
        is_serialized_str_type(Pattern[str]) -> True
        is_serialized_str_type(time) -> True
        is_serialized_str_type(timedelta) -> True
        is_serialized_str_type(IPv4Interface) -> True
        is_serialized_str_type(str) -> False
    """
    _LOG.debug("is_serialized_str_type called.", extra={"python_type": python_type})
    origin = get_origin(python_type)
    return (
        python_type
        in {
            IPv4Interface,
            IPv6Interface,
            IPvAnyInterface,
            Pattern,
            time,
            timedelta,
            UUID,
        }
        or origin is Pattern
    )


def is_set_type(python_type: object) -> bool:
    """Return True when python_type is set, frozenset, or a set/frozenset[T] alias.

    Examples:
        is_set_type(set) -> True
        is_set_type(frozenset) -> True
        is_set_type(set[int]) -> True
        is_set_type(frozenset[str]) -> True
        is_set_type(list[str]) -> False
        is_set_type(set[int] | None) -> False  # still wrapped
    """
    _LOG.debug("is_set_type called.", extra={"python_type": python_type})
    origin = get_origin(python_type)
    return python_type in _SET_TYPES or origin in _SET_TYPES


def is_str_type(python_type: object) -> bool:
    """Return True when python_type is str or a str subclass.

    PaymentCardNumber and similar str subclasses return True. Callers that need to
    prefer Enum over str (e.g. PtType.from_python_type) must check is_enum_type first.

    Examples:
        is_str_type(str) -> True
        is_str_type(PaymentCardNumber) -> True
        is_str_type(bytes) -> False
        is_str_type(str | None) -> False  # still wrapped
    """
    _LOG.debug("is_str_type called.", extra={"python_type": python_type})

    if python_type is str:
        return True

    if isinstance(python_type, type):
        try:
            return issubclass(python_type, str)
        except TypeError:
            return False

    return False


def is_type_var_type(python_type: object) -> bool:
    """Return True when python_type is a typing.TypeVar.

    Examples:
        is_type_var_type(TypeVar('T')) -> True
        is_type_var_type(str) -> False
        is_type_var_type(list[str]) -> False
    """
    _LOG.debug("is_type_var_type called.", extra={"python_type": python_type})
    return isinstance(python_type, TypeVar)


def is_url_type(python_type: object) -> bool:
    """Return True when python_type is a Pydantic URL/DSN class.

    Covers AnyUrl subclasses (AmqpDsn, KafkaDsn, ...) and multi-host DSNs like
    MongoDsn that inherit _BaseMultiHostUrl instead of AnyUrl.

    Examples:
        is_url_type(AnyUrl) -> True
        is_url_type(AmqpDsn) -> True
        is_url_type(MongoDsn) -> True
        is_url_type(str) -> False
        is_url_type(AnyUrl | None) -> False  # still wrapped
    """
    _LOG.debug("is_url_type called.", extra={"python_type": python_type})

    if not isinstance(python_type, type):
        return False

    try:
        # _BaseMultiHostUrl is private but is the only shared base for MongoDsn-style DSNs.
        return issubclass(python_type, AnyUrl) or issubclass(
            python_type, _BaseMultiHostUrl
        )
    except TypeError:
        return False
