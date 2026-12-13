"""Type aliases, Pydantic models, and dataclasses for computed and recursive field annotations."""

from __future__ import annotations

import sys
import typing
from collections.abc import Callable
from dataclasses import dataclass
from functools import cached_property
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field
from typing_extensions import TypeAliasType

if sys.version_info >= (3, 11):
    from typing import Self
else:
    from typing_extensions import Self

AdvancedAnnotatedAlias = TypeAliasType(
    "AdvancedAnnotatedAlias", Annotated[str, "alias-metadata"]
)
AdvancedChainedAlias = TypeAliasType("AdvancedChainedAlias", AdvancedAnnotatedAlias)
AdvancedMappingAlias = TypeAliasType("AdvancedMappingAlias", dict[str, float])
AdvancedOptionalAlias = TypeAliasType("AdvancedOptionalAlias", int | None)
AdvancedUnionAlias = TypeAliasType("AdvancedUnionAlias", int | str | None)


class AdvancedComputedModel(BaseModel):
    """Computed fields include properties, cached properties, and explicit return types."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    first: str
    last: str

    @computed_field  # type: ignore[prop-decorator]  # mypy does not support Pydantic computed_field over properties
    @cached_property
    def cached_name(self) -> str:
        """Return the cached full name."""
        return f"{self.first} {self.last}"

    @computed_field(alias="displayName")  # type: ignore[prop-decorator]  # mypy does not support Pydantic computed_field over properties
    @property
    def full_name(self) -> str:
        """Return the serialized full name."""
        return f"{self.first} {self.last}"

    @computed_field  # type: ignore[prop-decorator]  # mypy does not support Pydantic computed_field over properties
    @property
    def has_name(self) -> bool:
        """Return whether either name contains text."""
        return bool(self.first or self.last)

    @computed_field(return_type=int)  # type: ignore[prop-decorator]  # mypy does not support Pydantic computed_field over properties
    @property
    def name_length(self) -> int:
        """Return the length of the full name."""
        return len(self.full_name)

    @computed_field  # type: ignore[prop-decorator]  # mypy does not support Pydantic computed_field over properties
    @property
    def name_lengths(self) -> list[int]:
        """Return the separate first and last name lengths."""
        return [len(self.first), len(self.last)]

    @property
    def ordinary_property(self) -> str:
        """Return a property excluded from serialized fields."""
        return self.first

    @computed_field  # type: ignore[prop-decorator]  # mypy does not support Pydantic computed_field over properties
    @property
    def short_name_length(self) -> int | None:
        """Return the first name length when a first name is present."""
        return len(self.first) if self.first else None


class AdvancedComputedSubclass(AdvancedComputedModel):
    """Inherited computed properties retain their declared annotations."""

    middle: str


@dataclass(frozen=True, kw_only=True, slots=True)
class AdvancedSelfDataclass:
    """Self resolves within callables and tuples while literal values and metadata stay intact."""

    callback: Callable[[Self], Self]
    literal: Literal["Self"]
    metadata: Annotated[Self, Self]
    siblings: tuple[Self, ...]


class AdvancedSelfModel(BaseModel):
    """Self appears directly and within nested collection and metadata wrappers."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    annotated_parent: Annotated[Self | None, "parent-metadata"] = None
    children: list[Self] = Field(default_factory=list)
    legacy_children: typing.List[Self] = Field(default_factory=list)  # noqa: UP006 - typing.List keeps copy_with, which built-in list[Self] does not exercise when resolving Self
    lookup: dict[str, list[Self]] = Field(default_factory=dict)
    parent: Self | None = None
    value: int

    @computed_field  # type: ignore[prop-decorator]  # mypy does not support Pydantic computed_field over properties
    @property
    def computed_parent(self) -> Self | None:
        """Return the parent through a computed recursive field."""
        return self.parent


class AdvancedSelfSubclass(AdvancedSelfModel):
    """Inherited Self annotations bind to the concrete subclass."""

    label: str
