"""PyArrow-specific config for pydantic_to schema generation."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase


class PtPyArrowConfig(_FrozenPydanticModelBase):
    """PyArrow-specific options for pydantic_to generation.

    Holds PyArrow concerns that do not apply to other output types.
    """

    default_any_type: str = Field(
        default="pa.null()",
        description="PyArrow type expression for any fields.",
        min_length=1,
        examples=["pa.null()"],
    )
    default_bool_type: str = Field(
        default="pa.bool_()",
        description="PyArrow type expression for bool fields.",
        min_length=1,
        examples=["pa.bool_()"],
    )
    default_bytes_type: str = Field(
        default="pa.binary()",
        description="PyArrow type expression for bytes fields.",
        min_length=1,
        examples=["pa.binary()"],
    )
    default_callable_type: str = Field(
        default="pa.null()",
        description="PyArrow type expression for callable fields.",
        min_length=1,
        examples=["pa.null()"],
    )
    default_complex_type: str = Field(
        default="pa.string()",
        description="PyArrow type expression for complex fields.",
        min_length=1,
        examples=["pa.string()"],
    )
    default_custom_object_type: str = Field(
        default="pa.null()",
        description="PyArrow type expression for custom object fields.",
        min_length=1,
        examples=["pa.null()"],
    )
    default_date_type: str = Field(
        default="pa.date32()",
        description="PyArrow type expression for date fields.",
        min_length=1,
        examples=["pa.date32()"],
    )
    default_datetime_type: str = Field(
        default="pa.timestamp('us')",
        description="PyArrow type expression for datetime fields.",
        min_length=1,
        examples=["pa.timestamp('us')"],
    )
    default_decimal_type: str = Field(
        default="pa.string()",
        description="PyArrow type expression for decimal fields.",
        min_length=1,
        examples=["pa.string()"],
    )
    default_dict_type: str | None = Field(
        default=None,
        description="PyArrow type expression for dict fields; None infers the type from the field.",
        min_length=1,
        examples=[None],
    )
    default_float_type: str = Field(
        default="pa.float64()",
        description="PyArrow type expression for float fields.",
        min_length=1,
        examples=["pa.float64()"],
    )
    default_fraction_type: str = Field(
        default="pa.string()",
        description="PyArrow type expression for fraction fields.",
        min_length=1,
        examples=["pa.string()"],
    )
    default_int_type: str = Field(
        default="pa.int64()",
        description="PyArrow type expression for int fields.",
        min_length=1,
        examples=["pa.int64()"],
    )
    default_ip_range_type: str = Field(
        default="pa.string()",
        description="PyArrow type expression for ip range fields.",
        min_length=1,
        examples=["pa.string()"],
    )
    default_ip_type: str = Field(
        default="pa.string()",
        description="PyArrow type expression for ip fields.",
        min_length=1,
        examples=["pa.string()"],
    )
    default_none_type: str = Field(
        default="pa.null()",
        description="PyArrow type expression for none fields.",
        min_length=1,
        examples=["pa.null()"],
    )
    default_pt_model_type: str | None = Field(
        default=None,
        description="PyArrow type expression for pt model fields; None infers the type from the field.",
        min_length=1,
        examples=[None],
    )
    default_string_secret_type: str = Field(
        default="pa.string()",
        description="PyArrow type expression for string secret fields.",
        min_length=1,
        examples=["pa.string()"],
    )
    default_string_type: str = Field(
        default="pa.string()",
        description="PyArrow type expression for string fields.",
        min_length=1,
        examples=["pa.string()"],
    )
    default_time_type: str = Field(
        default="pa.time64('us')",
        description="PyArrow type expression for time fields.",
        min_length=1,
        examples=["pa.time64('us')"],
    )
    default_timedelta_type: str = Field(
        default="pa.duration('us')",
        description="PyArrow type expression for timedelta fields.",
        min_length=1,
        examples=["pa.duration('us')"],
    )
    default_url_type: str = Field(
        default="pa.string()",
        description="PyArrow type expression for url fields.",
        min_length=1,
        examples=["pa.string()"],
    )
    default_pt_model_collection_type: Literal["list", "large_list"] = Field(
        default="list",
        description="PyArrow list factory for collections containing structured models.",
        examples=["list", "large_list"],
    )
