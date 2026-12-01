"""Base output writer for pydantic_to schema generation."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from pathlib import Path

from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.dtos.pt_config import PydanticToFileConfig, PydanticToOutputType
from pydantic_to.output_generators.base_constants_generator import (
    BaseConstantsGenerator,
)
from pydantic_to.output_generators.base_schemas_generator import BaseSchemasGenerator


class BaseOutputWriter(ABC):
    """Write generated schemas for one PydanticToOutputType.

    Subclasses only need to define output_type, file extension, and generators.
    """

    @property
    @abstractmethod
    def output_type(self) -> PydanticToOutputType:
        """Return the PydanticToOutputType this writer writes."""
        raise NotImplementedError

    @property
    @abstractmethod
    def _constants_generator(self) -> BaseConstantsGenerator:
        """Return the constants generator for this output type."""
        raise NotImplementedError

    @property
    @abstractmethod
    def _output_file_extension(self) -> str:
        """Return the output file extension including the leading dot (e.g. '.py')."""
        raise NotImplementedError

    @property
    @abstractmethod
    def _schemas_generator(self) -> BaseSchemasGenerator:
        """Return the schemas generator for this output type."""
        raise NotImplementedError

    def write_schemas_and_constants(
        self,
        config: PydanticToFileConfig,
        output_dir: Path,
        traversed_fields: Sequence[PtTraversedField],
    ) -> None:
        """Write generated schema and/or constant files for one config entry."""
        if not config.write_schemas and not config.write_constants:
            return

        output_dir.mkdir(parents=True, exist_ok=True)

        if config.write_schemas:
            schemas_path = self._schemas_output_path(output_dir, config.file_name)
            schemas_path.write_text(
                self._schemas_generator.generate_schemas_content(
                    config,
                    traversed_fields,
                ),
                encoding="utf-8",
            )

        if config.write_constants:
            constants_path = self._constants_output_path(output_dir, config.file_name)
            constants_path.write_text(
                self._constants_generator.generate_constants_content(
                    config,
                    traversed_fields,
                ),
                encoding="utf-8",
            )

    def _constants_output_path(self, output_dir: Path, file_name: str) -> Path:
        """Return the constants output path for file_name under output_dir."""
        return (
            output_dir
            / f"{self.output_type.value}_constants_{file_name}{self._output_file_extension}"
        )

    def _schemas_output_path(self, output_dir: Path, file_name: str) -> Path:
        """Return the schemas output path for file_name under output_dir."""
        return (
            output_dir
            / f"{self.output_type.value}_schemas_{file_name}{self._output_file_extension}"
        )
