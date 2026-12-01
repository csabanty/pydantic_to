"""Runner that converts Pydantic models into generated schemas."""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from functools import cached_property
from pathlib import Path
from types import MappingProxyType

from pydantic_to.dtos.pt_config import PydanticToFileConfig, PydanticToOutputType
from pydantic_to.output_writers import (
    BaseOutputWriter,
    OutputWriterElastic,
    OutputWriterTypescript,
)
from pydantic_to.pydantic_model_traverser import PydanticModelTraverser

_LOG = logging.getLogger(__name__)


class PydanticToRunner:
    """Generate schemas from PydanticToFileConfig entries."""

    _pydantic_model_traverser = cached_property(lambda self: PydanticModelTraverser())
    _output_writers = cached_property(
        lambda self: MappingProxyType(
            {
                PydanticToOutputType.ELASTIC: OutputWriterElastic(),
                PydanticToOutputType.TYPESCRIPT: OutputWriterTypescript(),
            }
        )
    )

    def write_schemas_and_constants(
        self,
        pt_file_configs: Sequence[PydanticToFileConfig],
        output_dir: Path,
        output_type: PydanticToOutputType,
    ) -> None:
        """Write generated schemas for one output_type under output_dir."""
        output_dir.mkdir(parents=True, exist_ok=True)
        output_writer = self._output_writer_for(output_type)

        for config in pt_file_configs:
            _LOG.info(
                "Generating schemas for model file_name=%s models=%s output_type=%s",
                config.file_name,
                tuple(model.__name__ for model in config.models),
                output_type.value,
            )
            traversed_fields = tuple(
                self._pydantic_model_traverser.iter_traversed_fields(config)
            )
            output_writer.write_schemas_and_constants(
                config, output_dir, traversed_fields
            )

    def _output_writer_for(self, output_type: PydanticToOutputType) -> BaseOutputWriter:
        """Return the registered output writer for output_type."""
        writers: Mapping[PydanticToOutputType, BaseOutputWriter] = self._output_writers
        writer_maybe = writers.get(output_type)
        if writer_maybe is None:
            raise NotImplementedError(f"Unexpected PydanticToOutputType: {output_type}")

        return writer_maybe
