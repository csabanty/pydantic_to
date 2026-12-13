"""TypeScript-specific config for pydantic_to schema generation."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase


class PtTypescriptConfig(_FrozenPydanticModelBase):
    """TypeScript-specific options for pydantic_to generation.

    Holds TypeScript concerns that do not apply to other output types.
    """

    default_any_type: str = Field(
        default="unknown",
        description="Default TypeScript type used for Any fields.",
        min_length=1,
        examples=["unknown", "any"],
    )
    default_bool_type: str = Field(
        default="boolean",
        description="Default TypeScript type used for bool fields.",
        min_length=1,
        examples=["boolean"],
    )
    default_bytes_type: str = Field(
        default="string",
        description="Default TypeScript type used for bytes fields.",
        min_length=1,
        examples=["string", "ReadonlyArray<number>", "Uint8Array"],
    )
    default_callable_type: str = Field(
        default="unknown",
        description="Default TypeScript type used for callable fields.",
        min_length=1,
        examples=["unknown", "(...args: unknown[]) => unknown"],
    )
    default_complex_type: str = Field(
        default="string",
        description="Default TypeScript type used for complex fields.",
        min_length=1,
        examples=["string", "{ real: number; imag: number }"],
    )
    default_custom_object_type: str = Field(
        default="unknown",
        description="Default TypeScript type used for custom object fields.",
        min_length=1,
        examples=["unknown", "object"],
    )
    default_date_type: str = Field(
        default="string",
        description="Default TypeScript type used for date fields.",
        min_length=1,
        examples=["string", "Date"],
    )
    default_datetime_type: str = Field(
        default="string",
        description="Default TypeScript type used for datetime fields.",
        min_length=1,
        examples=["string", "Date"],
    )
    default_decimal_type: str = Field(
        default="string",
        description="Default TypeScript type used for Decimal fields.",
        min_length=1,
        examples=["string", "number"],
    )
    default_dict_type: str | None = Field(
        default=None,
        description="Default TypeScript type used for dictionaries. None infers Record<Key, Value> from the field.",
        min_length=1,
        examples=[None, "Readonly<Record<string, unknown>>"],
    )
    default_float_type: str = Field(
        default="number",
        description="Default TypeScript type used for float fields.",
        min_length=1,
        examples=["number"],
    )
    default_fraction_type: str = Field(
        default="string",
        description="Default TypeScript type used for Fraction fields, independently of Decimal fields.",
        min_length=1,
        examples=["string", "number"],
    )
    default_int_type: str = Field(
        default="number",
        description="Default TypeScript type used for int fields.",
        min_length=1,
        examples=["number", "bigint"],
    )
    default_ip_range_type: str = Field(
        default="string",
        description="Default TypeScript type used for IP network fields.",
        min_length=1,
        examples=["string"],
    )
    default_ip_type: str = Field(
        default="string",
        description="Default TypeScript type used for IP address fields.",
        min_length=1,
        examples=["string"],
    )
    default_none_type: str = Field(
        default="null",
        description="Default TypeScript type used for standalone None fields.",
        min_length=1,
        examples=["null"],
    )
    default_pt_model_collection_type: Literal["Array", "ReadonlyArray"] = Field(
        default="Array",
        description=(
            "TypeScript collection type for Pydantic models, dataclasses, and TypedDicts. "
            "Array preserves ElementType[] output; ReadonlyArray prevents adding or replacing elements."
        ),
        examples=["Array", "ReadonlyArray"],
    )
    default_pt_model_type: str | None = Field(
        default=None,
        description="Default TypeScript type used for Pydantic models, dataclasses, and TypedDicts. None uses the model name.",
        min_length=1,
        examples=[None, "Readonly<Record<string, unknown>>"],
    )
    default_string_secret_type: str = Field(
        default="string",
        description="Default TypeScript type used for masked secret fields.",
        min_length=1,
        examples=["string"],
    )
    default_string_type: str = Field(
        default="string",
        description="Default TypeScript type used for string fields.",
        min_length=1,
        examples=["string"],
    )
    default_url_type: str = Field(
        default="string",
        description="Default TypeScript type used for URL fields.",
        min_length=1,
        examples=["string", "URL"],
    )
