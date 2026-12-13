"""Base schemas generator for pydantic_to."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from functools import cached_property

from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.output_generators.pt_jinja import PtJinja
from pydantic_to.pt_config.pt_config import PtFileConfig


class BaseSchemasGenerator(ABC):
    """Generate schemas module content for one PtFileConfig."""

    _jinja = cached_property(lambda self: PtJinja())

    @abstractmethod
    def generate_schemas_content(
        self,
        config: PtFileConfig,
        traversed_fields: Sequence[PtTraversedField],
    ) -> str:
        """Return a string version of a schemas file for config.

        This is used by write_schemas methods to write schemas files.

        Args:
            config: File configuration specifying models and target schema options.
            traversed_fields: Pre-traversed fields for the models in config.

        Returns:
            Rendered schemas module source, e.g. Python or TypeScript code.
        """
        raise NotImplementedError
