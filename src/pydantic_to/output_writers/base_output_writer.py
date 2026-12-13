"""Base output writer for pydantic_to schema generation."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from pathlib import Path

from pydantic_to.dtos.internal_dtos import PtTraversedField
from pydantic_to.output_generators.base_constants_generator import (
    BaseConstantsGenerator,
)
from pydantic_to.output_generators.base_schemas_generator import BaseSchemasGenerator
from pydantic_to.pt_config.pt_config import PtFileConfig, PtOutputType
from pydantic_to.pt_config.pt_config_constants import PtConstantsOutputFileNameInput
from pydantic_to.pt_config.pt_config_schemas import PtSchemasOutputFileNameInput


class BaseOutputWriter(ABC):
    """Write generated schemas for one PtOutputType.

    Subclasses only need to define output_type, file extension, and generators.
    """

    @property
    @abstractmethod
    def output_type(self) -> PtOutputType:
        """Return the PtOutputType this writer writes.

        Returns:
            Target output format, e.g. PtOutputType.ELASTIC or PtOutputType.TYPESCRIPT.
        """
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

    def write_constants(
        self,
        config: PtFileConfig,
        output_dir: Path,
        traversed_fields: Sequence[PtTraversedField],
    ) -> None:
        """Write the generated constants file for one config entry.

        Creates output_dir if needed and writes {output_type}_constants_{file_name}{ext}.

        Args:
            config: File configuration specifying the output stem and constants options.
            output_dir: Directory where the constants file will be written.
            traversed_fields: Pre-traversed fields for the models in config.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        constants_path = output_dir / config.constants_config.output_file_name_func(
            PtConstantsOutputFileNameInput(
                file_name=config.file_name,
                output_file_extension=self._output_file_extension,
                output_type=self.output_type.value,
            )
        )
        constants_path.write_text(
            self._constants_generator.generate_constants_content(
                config,
                traversed_fields,
            ),
            encoding="utf-8",
        )

    def write_schemas(
        self,
        config: PtFileConfig,
        output_dir: Path,
        traversed_fields: Sequence[PtTraversedField],
    ) -> None:
        """Write the generated schemas file for one config entry.

        Creates output_dir if needed and writes {output_type}_schemas_{file_name}{ext}.

        Args:
            config: File configuration specifying the output stem and schema options.
            output_dir: Directory where the schemas file will be written.
            traversed_fields: Pre-traversed fields for the models in config.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        schemas_path = output_dir / config.schemas_config.output_file_name_func(
            PtSchemasOutputFileNameInput(
                file_name=config.file_name,
                output_file_extension=self._output_file_extension,
                output_type=self.output_type.value,
            )
        )
        schemas_path.write_text(
            self._schemas_generator.generate_schemas_content(
                config,
                traversed_fields,
            ),
            encoding="utf-8",
        )
