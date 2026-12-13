"""Base class for pydantic_to Annotated metadata."""

from __future__ import annotations

import sys
from abc import ABC, abstractmethod
from types import UnionType
from typing import Annotated, NewType, Union, cast, get_args, get_origin

from typing_extensions import NotRequired, Required

# Self landed in typing in 3.11; use typing_extensions on older runtimes.
if sys.version_info >= (
    3,
    11,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import Self
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import Self

from typing_slop import is_type_hint

from pydantic_to.pt_config.pt_config import PtOutputType

if sys.version_info >= (
    3,
    15,
):  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing import TypeForm
else:  # pragma: no cover - Python version guard; avoid skewing coverage across versions
    from typing_extensions import TypeForm


class BaseCustomTypeAnnotation(ABC):
    """Discover and validate annotations for one pydantic_to output type."""

    @property
    @abstractmethod
    def output_type(self) -> PtOutputType:
        """Return the target output type handled by this annotation.

        Returns:
            Target output format, e.g. PtOutputType.ELASTIC.
        """
        raise NotImplementedError

    @property
    @abstractmethod
    def python_type(self) -> type | None:
        """Return the required Python field base type, or None to accept any type.

        Returns:
            Required base type checked by validate_type_hint, e.g. str, Mapping, or None.
        """
        raise NotImplementedError

    @classmethod
    def get_valid_custom_annotations(
        cls, type_hint: TypeForm[object], *, recursive: bool = True
    ) -> tuple[type[Self], ...]:
        """Return validated annotation subclasses found on type_hint.

        Used by converters and generators to discover Annotated markers attached to a field.

        Args:
            type_hint: The type hint to inspect, e.g. Annotated[str, PtElasticTextField].
            recursive: When True, also return markers attached to nested container element types.

        Returns:
            Validated matching annotation classes in discovery order.

        Raises:
            TypeError: If any matching marker decorates an incompatible field type.

        Examples:
            >>> from typing import Annotated
            >>> from pydantic_to.pt_custom_annotations import (
            ...     PtCustomElasticAnnotation,
            ...     PtElasticTextField,
            ... )

            >>> PtCustomElasticAnnotation.get_valid_custom_annotations(
            ...     Annotated[str, PtElasticTextField]
            ... )
            (<class 'pydantic_to.pt_custom_annotations.annotations_elastic.PtElasticTextField'>,)

            >>> PtCustomElasticAnnotation.get_valid_custom_annotations(
            ...     list[Annotated[str, PtElasticTextField]],
            ...     recursive=False,
            ... )
            ()
        """
        if not recursive:
            # Run a recursive validation pass (return value unused) so invalid nested markers still raise TypeError.
            # e.g. list[Annotated[int, PtElasticTextField]] returns () for recursive=False, but still raises TypeError on int.
            cls.get_valid_custom_annotations(type_hint, recursive=True)

        valid_annotations: list[type[Self]] = []
        for value_hint, metadata in _get_type_hint_metadata(
            type_hint, recursive=recursive
        ):
            if (
                isinstance(metadata, type)
                and issubclass(metadata, cls)
                and metadata.output_type is cls.output_type
            ):
                # Example: for PtCustomElasticAnnotation.get_valid_custom_annotations(
                #     Annotated[str, "meta", PtTypescriptDateField, PtElasticTextField]
                # ):
                #   "meta"                -> skipped (not a class)
                #   PtTypescriptDateField -> skipped (not a subclass of PtCustomElasticAnnotation)
                #   PtElasticTextField    -> enters here with value_hint=str, metadata=PtElasticTextField
                metadata.validate_type_hint(value_hint)
                valid_annotations.append(metadata)

        return tuple(valid_annotations)

    @classmethod
    def validate_type_hint(cls, type_hint: TypeForm[object]) -> None:
        """Raise TypeError when type_hint is incompatible with cls.python_type.

        Called automatically by get_valid_custom_annotations; no-ops when cls.python_type is None.

        Args:
            type_hint: The decorated field type hint to validate against cls.python_type.

        Raises:
            TypeError: If cls.python_type is set and type_hint is not assignable to it.

        Examples:
            >>> from pydantic_to.pt_custom_annotations import PtElasticTextField

            >>> PtElasticTextField.validate_type_hint(str)

            >>> PtElasticTextField.validate_type_hint(int)
            Traceback (most recent call last):
                ...
            TypeError: PtElasticTextField requires a str field, got type_hint=<class 'int'>
        """
        python_type_required = cast("type | None", cls.python_type)
        if python_type_required is None:
            return

        if is_type_hint.is_subclass_type_hint(type_hint, python_type_required):
            return

        raise TypeError(
            f"{cls.__name__} requires a {python_type_required.__name__} field, "
            f"got type_hint={type_hint!r}"
        )


def _get_type_hint_metadata(
    type_hint: TypeForm[object], *, recursive: bool = False
) -> tuple[tuple[TypeForm[object], object], ...]:
    """Pair each Annotated metadata item with the inner value type it directly decorates.

    Keeping each marker paired with its own inner type lets callers reject a string marker placed on an integer,
    even when that Annotated type sits inside a union or container.

    Examples:
        _get_type_hint_metadata(Annotated[str, Marker])
            -> ((str, Marker),)

        _get_type_hint_metadata(Annotated[str, MarkerA, MarkerB] | None, recursive=False)
            -> ((str, MarkerA), (str, MarkerB))

        _get_type_hint_metadata(list[Annotated[str, Marker]], recursive=False)
            -> ()

        _get_type_hint_metadata(list[Annotated[str, Marker]], recursive=True)
            -> ((str, Marker),)
    """
    if isinstance(cast("object", type_hint), NewType):
        # e.g. UserId = NewType("UserId", Annotated[str, PtElasticTextField]) -> inspect Annotated[str, PtElasticTextField].
        # Casts are only to satisfy mypy/pyright.
        return _get_type_hint_metadata(
            cast("TypeForm[object]", cast("NewType", type_hint).__supertype__),
            recursive=recursive,
        )

    # Examples of origin / args:
    #   Annotated[str, MarkerA, MarkerB] -> origin=Annotated, args=(str, MarkerA, MarkerB)
    #   list[Annotated[str, Marker]] -> origin=list, args=(Annotated[str, Marker],)
    #   Annotated[str, Marker] | None -> origin=types.UnionType, args=(Annotated[str, Marker], NoneType)
    #   str -> origin=None, args=()
    origin = get_origin(type_hint)
    args = get_args(type_hint)
    metadata: tuple[tuple[TypeForm[object], object], ...] = ()
    if origin is Annotated:
        # e.g. for Annotated[str, MarkerA, "extra"], args is (str, MarkerA, "extra").
        # Pair args[0] (str) with each item in args[1:], then keep only (str,) in args so recursion below skips the markers.
        metadata = tuple((args[0], marker) for marker in args[1:])
        args = args[:1]

    if recursive or origin in (Annotated, NotRequired, Required, Union, UnionType):
        # Examples that enter when recursive=False:
        #     Annotated[str, Marker] | None
        #     Required[Annotated[str, Marker]]
        #     NotRequired[Annotated[str, Marker]]
        #     Annotated[Annotated[str, MarkerA], MarkerB]
        #
        # Additional examples that enter when recursive=True:
        #     list[Annotated[str, Marker]]
        #     dict[str, Annotated[str, Marker]]
        return (
            *metadata,
            *(
                pair
                for arg in args
                for pair in _get_type_hint_metadata(arg, recursive=recursive)
            ),
        )

    return metadata
