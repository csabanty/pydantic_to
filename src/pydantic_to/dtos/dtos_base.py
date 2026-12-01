"""Shared pydantic_to DTO base classes."""

from __future__ import annotations

import sys

# dataclass_transform landed in typing in 3.11; use typing_extensions on older runtimes.
if sys.version_info >= (3, 11):
    from typing import dataclass_transform
else:
    from typing_extensions import dataclass_transform

from pydantic import BaseModel, ConfigDict


@dataclass_transform()
class _FrozenPydanticModelBase(BaseModel):
    """Frozen base model with strict field handling and name-based population."""

    model_config = ConfigDict(
        populate_by_name=True, extra="forbid", frozen=True, strict=True
    )
