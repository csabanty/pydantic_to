"""Base constants generator for pydantic_to."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from functools import cached_property

from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.dtos.pt_config import PydanticToFileConfig
from pydantic_to.output_generators.pt_jinja import PtJinja


class BaseConstantsGenerator(ABC):
    """Generate constants module content for one PydanticToFileConfig."""

    _jinja = cached_property(lambda self: PtJinja())

    @abstractmethod
    def generate_constants_content(
        self,
        config: PydanticToFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return generated constants module source for config."""
        raise NotImplementedError
