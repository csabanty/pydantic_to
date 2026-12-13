"""Shared output style options for pydantic_to."""

from __future__ import annotations

from pydantic import Field

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase


class PtStyleConfig(_FrozenPydanticModelBase):
    """Control serialization, ordering, and headers for generated files."""

    json_indent: int = Field(
        default=4,
        description="Number of spaces used by json.dumps (e.g. for Elasticsearch mappings)",
        examples=[4, 2],
        ge=0,
    )
    sort_keys: bool = Field(
        default=False,
        description=(
            "Sort traversed fields, constants, interface fields, and mapping keys alphabetically. "
            "Otherwise preserve declaration and insertion order. Model order and dynamic template precedence are preserved."
        ),
        examples=[False, True],
    )
    write_generated_timestamps: bool = Field(
        default=False,
        description="Include the current UTC timestamp in generated file headers.",
        examples=[False, True],
    )
