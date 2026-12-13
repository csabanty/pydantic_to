"""Elasticsearch output writer for pydantic_to."""

from __future__ import annotations

from functools import cached_property

from pydantic_to.output_generators import (
    ConstantsFileGeneratorElastic,
    SchemasFileGeneratorElastic,
)
from pydantic_to.output_writers.base_output_writer import BaseOutputWriter
from pydantic_to.pt_config.pt_config import PtOutputType


class OutputWriterElastic(BaseOutputWriter):
    """Write Elasticsearch schema and constant modules from traversed fields."""

    _constants_generator = cached_property(lambda self: ConstantsFileGeneratorElastic())
    _output_file_extension = cached_property(lambda self: ".py")
    _schemas_generator = cached_property(lambda self: SchemasFileGeneratorElastic())
    output_type = cached_property(lambda self: PtOutputType.ELASTIC)
