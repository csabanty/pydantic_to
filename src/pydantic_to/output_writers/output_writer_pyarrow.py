"""PyArrow output writer for pydantic_to."""

from __future__ import annotations

from functools import cached_property

from pydantic_to.output_generators import (
    ConstantsFileGeneratorPyArrow,
    SchemasFileGeneratorPyArrow,
)
from pydantic_to.output_writers.base_output_writer import BaseOutputWriter
from pydantic_to.pt_config.pt_config import PtOutputType


class OutputWriterPyArrow(BaseOutputWriter):
    """Write PyArrow schema and constant modules from traversed fields."""

    _constants_generator = cached_property(lambda self: ConstantsFileGeneratorPyArrow())
    _output_file_extension = cached_property(lambda self: ".py")
    _schemas_generator = cached_property(lambda self: SchemasFileGeneratorPyArrow())
    output_type = cached_property(lambda self: PtOutputType.PYARROW)
