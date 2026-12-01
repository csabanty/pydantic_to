"""Helpers that extract concrete types from Python/Pydantic type hints."""

from __future__ import annotations

import sys
from collections.abc import Mapping
from enum import Enum
from functools import lru_cache
from logging import getLogger
from types import MappingProxyType
from typing import Annotated, Any, NewType, cast, get_args, get_origin, get_type_hints

from pydantic import BaseModel

from typing_utils.is_python_type import (
    is_dataclass_type,
    is_list_type,
    is_pydantic_model_type,
)

_LOG = getLogger(__name__)


def get_enum_member_values(python_type: object) -> tuple[object, ...]:
    """Return Enum member values for an already-resolved Enum class.

    Callers must already know python_type is an Enum class (e.g. after PtType.ENUM).

    Examples:
        get_enum_member_values(Color) -> ('red', 'blue')  # class Color(str, Enum)
        get_enum_member_values(Priority) -> (1, 2)  # class Priority(IntEnum)
    """
    _LOG.debug("get_enum_member_values called.", extra={"python_type": python_type})
    enum_type = cast(type[Enum], python_type)
    return tuple(member.value for member in enum_type)


def get_enum_value_type(python_type: object) -> object:
    """Return the shared scalar type for an Enum's member values.

    Callers must already know python_type is an Enum class (e.g. after PtType.ENUM).
    All-int enums map to int; everything else maps to str.

    Examples:
        get_enum_value_type(Priority) -> int  # IntEnum values 1, 2
        get_enum_value_type(Color) -> str  # str Enum values 'red', 'blue'
    """
    _LOG.debug("get_enum_value_type called.", extra={"python_type": python_type})
    values = get_enum_member_values(python_type)
    if values and all(
        isinstance(value, int) and not isinstance(value, bool) for value in values
    ):
        return int
    return str


@lru_cache(maxsize=500)
def get_list_element_expandable_model_type(type_hint: object) -> type | None:
    """Return the BaseModel or dataclass element type for list-like hints, else None.

    Unwraps Optional/Union/Annotated first, then requires a list-like whose element
    type is an expandable nested object (Pydantic BaseModel excluding RootModel, or a
    dataclass class) after the same unwrap for the element.

    Examples:
        get_list_element_expandable_model_type(list[SomeModel]) -> SomeModel
        get_list_element_expandable_model_type(list[SomeDataclass]) -> SomeDataclass
        get_list_element_expandable_model_type(deque[SomeModel] | None) -> SomeModel
        get_list_element_expandable_model_type(list[str]) -> None
        get_list_element_expandable_model_type(SomeModel) -> None
        get_list_element_expandable_model_type(list) -> None
    """
    _LOG.debug(
        "get_list_element_expandable_model_type called.",
        extra={"type_hint": type_hint},
    )

    python_type = get_type_from_type_hint(type_hint)
    if not is_list_type(python_type):
        _LOG.debug(
            "get_list_element_expandable_model_type returned None (not list-like).",
            extra={"type_hint": type_hint, "python_type": python_type},
        )
        return None

    element_type = get_type_from_type_hint(get_list_element_type(python_type))

    if is_pydantic_model_type(element_type) or is_dataclass_type(element_type):
        _LOG.debug(
            "get_list_element_expandable_model_type returned element model.",
            extra={"type_hint": type_hint, "result": element_type},
        )
        return cast(type, element_type)

    _LOG.debug(
        "get_list_element_expandable_model_type returned None (element not expandable).",
        extra={"type_hint": type_hint, "element_type": element_type},
    )
    return None


@lru_cache(maxsize=500)
def get_list_element_pydantic_model_type(type_hint: object) -> type[BaseModel] | None:
    """Return the BaseModel element type for list-like[Model] hints, else None.

    Unwraps Optional/Union/Annotated first, then requires a list-like whose element
    type is a Pydantic BaseModel (after the same unwrap for the element).

    Examples:
        get_list_element_pydantic_model_type(list[SomeModel]) -> SomeModel
        get_list_element_pydantic_model_type(deque[SomeModel] | None) -> SomeModel
        get_list_element_pydantic_model_type(Iterable[SomeModel]) -> SomeModel
        get_list_element_pydantic_model_type(Annotated[list[SomeModel], 'x']) -> SomeModel
        get_list_element_pydantic_model_type(list[Annotated[SomeModel, 'x']]) -> SomeModel
        get_list_element_pydantic_model_type(list[SomeModel | None]) -> SomeModel
        get_list_element_pydantic_model_type(list[str]) -> None
        get_list_element_pydantic_model_type(SomeModel) -> None
        get_list_element_pydantic_model_type(dict[str, SomeModel]) -> None
        get_list_element_pydantic_model_type(list) -> None
    """
    _LOG.debug(
        "get_list_element_pydantic_model_type called.", extra={"type_hint": type_hint}
    )

    python_type = get_type_from_type_hint(type_hint)
    if not is_list_type(python_type):
        _LOG.debug(
            "get_list_element_pydantic_model_type returned None (not list-like).",
            extra={"type_hint": type_hint, "python_type": python_type},
        )
        return None

    element_type = get_type_from_type_hint(get_list_element_type(python_type))

    # Keep the historical BaseModel subclass check (including RootModel) rather than
    # is_pydantic_model_type, which excludes RootModel for nested-object expansion.
    # Python 3.10: generic aliases like list[str] can pass isinstance(..., type) but fail issubclass.
    try:
        is_base_model = isinstance(element_type, type) and issubclass(
            element_type, BaseModel
        )
    except TypeError:
        is_base_model = False

    if not is_base_model:
        _LOG.debug(
            "get_list_element_pydantic_model_type returned None (element is not a BaseModel).",
            extra={"type_hint": type_hint, "element_type": element_type},
        )
        return None

    _LOG.debug(
        "get_list_element_pydantic_model_type returned element model.",
        extra={"type_hint": type_hint, "result": element_type},
    )
    return cast(type[BaseModel], element_type)


def get_list_element_type(python_type: object) -> object:
    """Return the element type for an already-resolved list-like[T] hint.

    Callers must already know python_type is list-like (e.g. after PtType.LIST).
    Covers list, deque, Iterable, MutableSequence, and Sequence. Bare forms with
    no args default to Any.

    Examples:
        get_list_element_type(list[str]) -> str
        get_list_element_type(deque[int | None]) -> int | None
        get_list_element_type(Iterable[str]) -> str
        get_list_element_type(MutableSequence[bool]) -> bool
        get_list_element_type(Sequence[str]) -> str
        get_list_element_type(list) -> Any
    """
    _LOG.debug("get_list_element_type called.", extra={"python_type": python_type})
    args = get_args(python_type)
    return args[0] if args else Any


def get_literal_value_type(python_type: object) -> object:
    """Return the shared scalar type for a Literal's fixed values.

    Callers must already know python_type is a Literal (e.g. after PtType.LITERAL).
    All-int literals map to int; everything else maps to str.

    Examples:
        get_literal_value_type(Literal[1, 2]) -> int
        get_literal_value_type(Literal['a', 'b']) -> str
    """
    _LOG.debug("get_literal_value_type called.", extra={"python_type": python_type})
    values = get_literal_values(python_type)
    if values and all(
        isinstance(value, int) and not isinstance(value, bool) for value in values
    ):
        return int
    return str


def get_literal_values(python_type: object) -> tuple[object, ...]:
    """Return fixed values for an already-resolved Literal[...] alias.

    Callers must already know python_type is a Literal (e.g. after PtType.LITERAL).

    Examples:
        get_literal_values(Literal['a', 'b']) -> ('a', 'b')
        get_literal_values(Literal[1, 2]) -> (1, 2)
    """
    _LOG.debug("get_literal_values called.", extra={"python_type": python_type})
    return get_args(python_type)


def get_mapping_key_type(python_type: object) -> object:
    """Return the key type for an already-resolved dict/Mapping[K, V].

    Callers must already know python_type is dict-like (e.g. after PtType.DICT).
    Missing args default to str.

    Examples:
        get_mapping_key_type(dict[str, int]) -> str
        get_mapping_key_type(Mapping[int, float]) -> int
        get_mapping_key_type(dict) -> str
    """
    _LOG.debug("get_mapping_key_type called.", extra={"python_type": python_type})
    args = get_args(python_type)
    return args[0] if args else str


def get_mapping_value_type(python_type: object) -> object:
    """Return the value type for an already-resolved dict/Mapping[K, V].

    Callers must already know python_type is dict-like (e.g. after PtType.DICT).
    Missing args default to Any.

    Examples:
        get_mapping_value_type(dict[str, int]) -> int
        get_mapping_value_type(Mapping[str, float]) -> float
        get_mapping_value_type(dict) -> Any
    """
    _LOG.debug("get_mapping_value_type called.", extra={"python_type": python_type})
    args = get_args(python_type)
    return args[1] if len(args) > 1 else Any


def get_pydantic_model_type_hints(model_class: type) -> Mapping[str, Any]:
    """Return resolved type hints for a Pydantic model or dataclass, including inherited aliases.

    Examples:
        class Nested(BaseModel):
            flag: bool

        class Example(BaseModel):
            count: int | None = None
            labeled: Annotated[str, 'label']
            nested: Nested
            tags: list[str]

        get_pydantic_model_type_hints(Example) -> {
            'count': int | None,
            'labeled': Annotated[str, 'label'],
            'nested': Nested,
            'tags': list[str],
        }

        @dataclass(frozen=True, kw_only=True, slots=True)
        class ExampleDataclass:
            value: str

        get_pydantic_model_type_hints(ExampleDataclass) -> {'value': str}
    """
    _LOG.debug(
        "get_pydantic_model_type_hints called.", extra={"model_class": model_class}
    )
    module_globals: dict[str, Any] = {}

    # Walk every class in the inheritance chain and collect that class's module globals.
    #
    # Why: a subclass often lives in a different file than its parent. If the parent
    # annotates a field with a name defined only in the parent's module (e.g. a local
    # type alias), resolving the child's hints needs the parent's module dict too.
    #
    # e.g. parent.py defines MyAlias = Annotated[str, 'x'] and class Parent with label: MyAlias.
    # child.py does class Child(Parent).
    # Without merging parent.py's globals, get_type_hints(Child) can fail to resolve MyAlias.
    #
    # Example walk for User:
    # INFO     ... get_pydantic_model_type_hints called. | data={"model_class": "<class '...User'>"}
    # INFO     ... model_class visiting cls. | data={..., "module_class_mro_cls": "<class '...User'>"}
    # INFO     ... model_class visiting cls. | data={..., "module_class_mro_cls": "<class '...PersonBase'>"}
    # INFO     ... model_class visiting cls. | data={..., "module_class_mro_cls": "<class 'pydantic.main.BaseModel'>"}
    # INFO     ... model_class visiting cls. | data={..., "module_class_mro_cls": "<class 'abc.ABC'>"}
    # INFO     ... model_class visiting cls. | data={..., "module_class_mro_cls": "<class 'object'>"}
    # INFO     ... module_globals assembled. | data={..., "module_globals": REDACTED_TOO_MUCH_DATA }
    for cls in model_class.mro():
        _LOG.debug(
            "model_class visiting cls.",
            extra={"model_class": model_class, "module_class_mro_cls": cls},
        )
        mod = sys.modules.get(cls.__module__)
        if mod is not None:
            module_globals.update(vars(mod))

    _LOG.debug(
        "module_globals assembled.",
        extra={"model_class": model_class, "module_globals": module_globals},
    )

    # Pass the same merged dict as both globalns and localns so names from parent
    # modules and string forward refs (e.g. "User") resolve consistently.
    type_hints = get_type_hints(
        model_class,
        globalns=module_globals,
        localns=module_globals,
        # keep include_extras=True so Annotated metadata like BeforeValidator(...) and Field(...)
        # are preserved for downstream inspection.
        include_extras=True,
    )

    _LOG.debug(
        "type_hints assembled.",
        extra={"model_class": model_class, "type_hints": type_hints},
    )

    return MappingProxyType(type_hints)


def get_set_element_type(python_type: object) -> object:
    """Return the element type for an already-resolved set/frozenset[T].

    Callers must already know python_type is a set/frozenset (e.g. after PtType.SET).
    Bare set/frozenset with no args defaults to Any.

    Examples:
        get_set_element_type(set[int]) -> int
        get_set_element_type(frozenset[str]) -> str
        get_set_element_type(set) -> Any
    """
    _LOG.debug("get_set_element_type called.", extra={"python_type": python_type})
    args = get_args(python_type)
    return args[0] if args else Any


@lru_cache(maxsize=500)
def get_type_from_type_hint(type_hint: object) -> object:
    """Extract the concrete base type, unwrapping Optional/Union and Annotated.

    Examples:
        get_type_from_type_hint(int) -> int
        get_type_from_type_hint(int | None) -> int
        get_type_from_type_hint(None | str) -> str
        get_type_from_type_hint(Annotated[str, 'x']) -> str
        get_type_from_type_hint(Annotated[int | None, 'x']) -> int
        get_type_from_type_hint(Annotated[list[str] | None, 'x']) -> list[str]
        get_type_from_type_hint(list[str] | None) -> list[str]
        get_type_from_type_hint(list[str]) -> list[str]
        get_type_from_type_hint(dict[str, int]) -> dict[str, int]
        get_type_from_type_hint(Union[int, str]) -> Union[int, str]  # no None; leave intact
        get_type_from_type_hint(User | None) -> User
        get_type_from_type_hint(Annotated[int, BeforeValidator(...), Field(ge=0)]) -> int

    Debug Examples:

        1. int | None

        INFO     ... get_type_from_type_hint called. | data={"type_hint": "int | None"}
        INFO     ... get_type_from_type_hint called get_origin. | data={"origin": "<class 'types.UnionType'>", "type_hint": "int | None"}
        INFO     ... get_type_from_type_hint unwrapped args. | data={"call_args": ["<class 'int'>", "<class 'NoneType'>"], "type_hint": "int | None"}
        INFO     ... get_type_from_type_hint set a new current (NoneType case). | data={"current": "<class 'int'>", "type_hint": "int | None"}
        INFO     ... get_type_from_type_hint called get_origin. | data={"origin": null, "type_hint": "int | None"}
        INFO     ... get_type_from_type_hint returned current (NoneType origin case). | data={"current": "<class 'int'>", "type_hint": "int | None"}

        2. SomePydanticModel

        INFO     ... get_type_from_type_hint called. | data={"type_hint": "<class '...SomePydanticModel'>"}
        INFO     ... get_type_from_type_hint called get_origin. | data={"origin": null, "type_hint": "<class '...SomePydanticModel'>"}
        INFO     ... get_type_from_type_hint returned current (NoneType origin case). | data={"current": "<class '...SomePydanticModel'>", "type_hint": "<class '...SomePydanticModel'>"}

        3. Annotated[int, "x"]

        INFO     ... get_type_from_type_hint called. | data={"type_hint": "typing.Annotated[int, 'x']"}
        INFO     ... get_type_from_type_hint called get_origin. | data={"origin": "<class 'typing.Annotated'>", "type_hint": "typing.Annotated[int, 'x']"}
        INFO     ... get_type_from_type_hint unwrapped args. | data={"call_args": ["<class 'int'>", "x"], "type_hint": "typing.Annotated[int, 'x']"}
        INFO     ... get_type_from_type_hint set a new current (Annotated case). | data={"current": "<class 'int'>", "type_hint": "typing.Annotated[int, 'x']"}
        INFO     ... get_type_from_type_hint called get_origin. | data={"origin": null, "type_hint": "typing.Annotated[int, 'x']"}
        INFO     ... get_type_from_type_hint returned current (NoneType origin case). | data={"current": "<class 'int'>", "type_hint": "typing.Annotated[int, 'x']"}

        4. Union[int, str]

        INFO     ... get_type_from_type_hint called. | data={"type_hint": "typing.Union[int, str]"}
        INFO     ... get_type_from_type_hint called get_origin. | data={"origin": "typing.Union", "type_hint": "typing.Union[int, str]"}
        INFO     ... get_type_from_type_hint unwrapped args. | data={"call_args": ["<class 'int'>", "<class 'str'>"], "type_hint": "typing.Union[int, str]"}
        INFO     ... get_type_from_type_hint returned current (end case). | data={"current": "typing.Union[int, str]", "type_hint": "typing.Union[int, str]"}
    """
    _LOG.debug("get_type_from_type_hint called.", extra={"type_hint": type_hint})

    current: object = type_hint
    while True:
        origin = get_origin(current)
        _LOG.debug(
            "get_type_from_type_hint called get_origin.",
            extra={"type_hint": type_hint, "origin": origin},
        )
        if origin is None:
            # NewType('UserId', int) is a named alias; peel to the underlying type.
            # e.g. UserId -> int
            if isinstance(current, NewType):
                current = current.__supertype__
                _LOG.debug(
                    "get_type_from_type_hint set a new current (NewType case).",
                    extra={"type_hint": type_hint, "current": current},
                )
                continue

            # Nothing left to unwrap — a plain class or type.
            # e.g. int, date, or class User(BaseModel): ...
            _LOG.debug(
                "get_type_from_type_hint returned current (NoneType origin case).",
                extra={"type_hint": type_hint, "current": current},
            )
            return current

        args = list(get_args(current))
        _LOG.debug(
            "get_type_from_type_hint unwrapped args.",
            extra={"type_hint": type_hint, "call_args": args},
        )

        # Drop None from optional unions, then keep unwrapping whatever remains.
        # e.g. int | None -> int
        # e.g. Annotated[str, 'x'] | None -> Annotated[str, 'x'] (next loop peels Annotated)
        #
        # Caveat: if there are multiple non-None members (int | str | None), we keep only
        # the first non-None one. In practice PEP 604 treats int | str | None and
        # str | int | None as equal, so order is stable for caching.
        if args and any(arg is type(None) for arg in args):
            non_none = [arg for arg in args if arg is not type(None)]
            current = non_none[0] if non_none else current
            _LOG.debug(
                "get_type_from_type_hint set a new current (NoneType case).",
                extra={"type_hint": type_hint, "current": current},
            )
            continue

        # Peel Annotated[T, metadata...] down to T (validators/Field info are dropped here).
        # e.g. Annotated[int, BeforeValidator(...), Field(ge=0)] -> int
        if origin is Annotated:
            current = args[0] if args else current
            _LOG.debug(
                "get_type_from_type_hint set a new current (Annotated case).",
                extra={"type_hint": type_hint, "current": current},
            )
            continue

        # Stop for containers and non-optional unions — return them as-is.
        # e.g. list[str] -> list[str]; dict[str, int] -> dict[str, int]
        # e.g. Union[int, str] -> Union[int, str] (no None to drop)
        _LOG.debug(
            "get_type_from_type_hint returned current (end case).",
            extra={"type_hint": type_hint, "current": current},
        )
        return current
