"""Runner that converts Pydantic models, dataclasses, and TypedDicts into generated schemas."""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from functools import cached_property
from pathlib import Path
from types import MappingProxyType

from pydantic_to.output_generators import (
    ConstantsFileGeneratorElastic,
    ConstantsFileGeneratorPyArrow,
    ConstantsFileGeneratorTypescript,
    SchemasFileGeneratorElastic,
    SchemasFileGeneratorPyArrow,
    SchemasFileGeneratorTypescript,
)
from pydantic_to.output_generators.base_constants_generator import (
    BaseConstantsGenerator,
)
from pydantic_to.output_generators.base_schemas_generator import BaseSchemasGenerator
from pydantic_to.output_writers import (
    BaseOutputWriter,
    OutputWriterElastic,
    OutputWriterPyArrow,
    OutputWriterTypescript,
)
from pydantic_to.pt_config.pt_config import PtFileConfig, PtOutputType
from pydantic_to.utils.model_traverser import PtModelTraverser

_LOG = logging.getLogger(__name__)


class PtRunner:
    """Convert configured models into Elasticsearch, PyArrow, or TypeScript schemas and constants.

    `PtRunner` is the main entrypoint for generation. Pass one or more
    `PtFileConfig` values, choose a `PtOutputType`, and either:

    - render content in memory with `generate_schemas` / `generate_constants`
    - write files under an output directory with `write_schemas` / `write_constants`

    Examples:
        >>> from pydantic import BaseModel
        >>> from pydantic_to import PtFileConfig, PtOutputType, PtRunner

        >>> class Company(BaseModel):
        ...     name: str

        >>> config = PtFileConfig(file_name="company", models=(Company,))
        >>> content = PtRunner().generate_schemas(
        ...     config, PtOutputType.TYPESCRIPT
        ... )
        >>> "interface Company" in content
        True
    """

    _constants_generators = cached_property(
        lambda self: MappingProxyType(
            {
                PtOutputType.ELASTIC: ConstantsFileGeneratorElastic(),
                PtOutputType.PYARROW: ConstantsFileGeneratorPyArrow(),
                PtOutputType.TYPESCRIPT: ConstantsFileGeneratorTypescript(),
            }
        )
    )
    _output_writers = cached_property(
        lambda self: MappingProxyType(
            {
                PtOutputType.ELASTIC: OutputWriterElastic(),
                PtOutputType.PYARROW: OutputWriterPyArrow(),
                PtOutputType.TYPESCRIPT: OutputWriterTypescript(),
            }
        )
    )
    _pydantic_model_traverser = cached_property(lambda self: PtModelTraverser())
    _schemas_generators = cached_property(
        lambda self: MappingProxyType(
            {
                PtOutputType.ELASTIC: SchemasFileGeneratorElastic(),
                PtOutputType.PYARROW: SchemasFileGeneratorPyArrow(),
                PtOutputType.TYPESCRIPT: SchemasFileGeneratorTypescript(),
            }
        )
    )

    def generate_constants(
        self,
        config: PtFileConfig,
        output_type: PtOutputType,
    ) -> str:
        """Render generated constants file content for one config and output type.

        Returns the rendered module source without writing to disk.

        Args:
            config: File configuration specifying models, field filters, and constants options.
            output_type: Target output format, e.g. `PtOutputType.ELASTIC` or `PtOutputType.TYPESCRIPT`.

        Returns:
            Rendered constants file contents for `output_type`.

        Raises:
            NotImplementedError: If `output_type` has no registered constants generator.
        """
        constants_generator = self._constants_generator_for(output_type)
        traversed_fields = tuple(
            self._pydantic_model_traverser.iter_traversed_fields(config)
        )
        return constants_generator.generate_constants_content(config, traversed_fields)

    def generate_schemas(
        self,
        config: PtFileConfig,
        output_type: PtOutputType,
    ) -> str:
        """Render generated schemas file content for one config and output type.

        Returns the rendered schema definitions without writing to disk.

        Args:
            config: File configuration specifying models, field filters, and target-specific options.
            output_type: Target output format, e.g. `PtOutputType.ELASTIC` or `PtOutputType.TYPESCRIPT`.

        Returns:
            Rendered schemas file contents for `output_type`.

        Raises:
            NotImplementedError: If `output_type` has no registered schemas generator.
        """
        schemas_generator = self._schemas_generator_for(output_type)
        traversed_fields = tuple(
            self._pydantic_model_traverser.iter_traversed_fields(config)
        )
        return schemas_generator.generate_schemas_content(config, traversed_fields)

    def write_constants(
        self,
        file_configs: Sequence[PtFileConfig],
        output_dir: Path,
        output_type: PtOutputType,
    ) -> None:
        """Write generated constants files for one output type under `output_dir`.

        Creates `output_dir` if needed and writes one constants file per config.

        Args:
            file_configs: File configurations to render and write.
            output_dir: Directory where generated constants files will be written.
            output_type: Target output format, e.g. `PtOutputType.ELASTIC` or `PtOutputType.TYPESCRIPT`.

        Raises:
            NotImplementedError: If `output_type` has no registered output writer.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        output_writer = self._output_writer_for(output_type)

        for config in file_configs:
            _LOG.debug(
                "Generating constants for model file_name=%s models=%s output_type=%s",
                config.file_name,
                tuple(model.__name__ for model in config.models),
                output_type.value,
            )
            traversed_fields = tuple(
                self._pydantic_model_traverser.iter_traversed_fields(config)
            )
            output_writer.write_constants(config, output_dir, traversed_fields)

    def write_schemas(
        self,
        file_configs: Sequence[PtFileConfig],
        output_dir: Path,
        output_type: PtOutputType,
    ) -> None:
        """Write generated schemas files for one output type under `output_dir`.

        Creates `output_dir` if needed and writes one schemas file per config.

        Args:
            file_configs: File configurations to render and write.
            output_dir: Directory where generated schemas files will be written.
            output_type: Target output format, e.g. `PtOutputType.ELASTIC` or `PtOutputType.TYPESCRIPT`.

        Raises:
            NotImplementedError: If `output_type` has no registered output writer.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        output_writer = self._output_writer_for(output_type)

        for config in file_configs:
            _LOG.debug(
                "Generating schemas for model file_name=%s models=%s output_type=%s",
                config.file_name,
                tuple(model.__name__ for model in config.models),
                output_type.value,
            )
            traversed_fields = tuple(
                self._pydantic_model_traverser.iter_traversed_fields(config)
            )
            output_writer.write_schemas(config, output_dir, traversed_fields)

    def _constants_generator_for(
        self, output_type: PtOutputType
    ) -> BaseConstantsGenerator:
        """Return the registered constants generator for `output_type`."""
        generators: Mapping[PtOutputType, BaseConstantsGenerator] = (
            self._constants_generators
        )
        generator_maybe = generators.get(output_type)
        if generator_maybe is None:
            raise NotImplementedError(f"Unexpected PtOutputType: {output_type}")

        return generator_maybe

    def _output_writer_for(self, output_type: PtOutputType) -> BaseOutputWriter:
        """Return the registered output writer for `output_type`."""
        writers: Mapping[PtOutputType, BaseOutputWriter] = self._output_writers
        writer_maybe = writers.get(output_type)
        if writer_maybe is None:
            raise NotImplementedError(f"Unexpected PtOutputType: {output_type}")

        return writer_maybe

    def _schemas_generator_for(self, output_type: PtOutputType) -> BaseSchemasGenerator:
        """Return the registered schemas generator for `output_type`."""
        generators: Mapping[PtOutputType, BaseSchemasGenerator] = (
            self._schemas_generators
        )
        generator_maybe = generators.get(output_type)
        if generator_maybe is None:
            raise NotImplementedError(f"Unexpected PtOutputType: {output_type}")

        return generator_maybe
