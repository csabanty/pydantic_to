"""TypeScript output writer for pydantic_to."""

from __future__ import annotations

from functools import cached_property

from pydantic_to.dtos.pt_config import PydanticToOutputType
from pydantic_to.output_generators import (
    ConstantsFileGeneratorTypescript,
    SchemasFileGeneratorTypescript,
)
from pydantic_to.output_writers.base_output_writer import BaseOutputWriter


class OutputWriterTypescript(BaseOutputWriter):
    """Write TypeScript schema and constant modules from traversed fields."""

    _constants_generator = cached_property(
        lambda self: ConstantsFileGeneratorTypescript()
    )
    _output_file_extension = cached_property(lambda self: ".ts")
    _schemas_generator = cached_property(lambda self: SchemasFileGeneratorTypescript())
    output_type = cached_property(lambda self: PydanticToOutputType.TYPESCRIPT)
