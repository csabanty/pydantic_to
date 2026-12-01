"""Base class for pydantic_to Annotated metadata."""

from __future__ import annotations

import sys
from abc import ABC, abstractmethod
from typing import Annotated, cast, get_args, get_origin

# Self landed in typing in 3.11; use typing_extensions on older runtimes.
if sys.version_info >= (3, 11):
    from typing import Self
else:
    from typing_extensions import Self

from pydantic_to.dtos.pt_config import PydanticToOutputType
from typing_utils import get_type_from_type_hint


class BaseTypeAnnotation(ABC):
    """Discover and validate annotations for one pydantic_to output type."""

    @property
    @abstractmethod
    def output_type(self) -> PydanticToOutputType:
        """Return the output type supported by this annotation."""
        ...

    @property
    @abstractmethod
    def python_type(self) -> type | None:
        """Return the required Python field type, or None for any type."""
        ...

    @classmethod
    def get_annotations(cls, type_hint: object) -> tuple[type[Self], ...]:
        """Return matching annotation classes carried by type_hint."""
        origin = get_origin(type_hint)
        if origin is None:
            return ()

        if origin is Annotated:
            return tuple(
                annotation
                for annotation in get_args(type_hint)[1:]
                if isinstance(annotation, type)
                and issubclass(annotation, cls)
                and annotation.output_type is cls.output_type
            )

        return tuple(
            annotation
            for arg in get_args(type_hint)
            for annotation in cls.get_annotations(arg)
        )

    @classmethod
    def validate_type_hint(cls, type_hint: object) -> None:
        """Raise when type_hint is incompatible with the optional python_type."""
        python_type_required = cast(type | None, cls.python_type)
        if python_type_required is None:
            return

        python_type = get_type_from_type_hint(type_hint)
        concrete_type = get_origin(python_type) or python_type
        if isinstance(concrete_type, type) and issubclass(
            concrete_type, python_type_required
        ):
            return

        raise TypeError(
            f"{cls.__name__} requires a {python_type_required.__name__} field, "
            f"got type_hint={type_hint!r}"
        )
