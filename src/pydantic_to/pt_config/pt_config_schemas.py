"""Schema-related config namespace for pydantic_to."""

from __future__ import annotations

from collections.abc import Callable
from typing import Annotated, Literal, TypeAlias

from pydantic import Field, WithJsonSchema

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase


class PtSchemasOutputFileNameInput(_FrozenPydanticModelBase):
    """Input context for `PtSchemasConfig.output_file_name_func`."""

    file_name: str = Field(
        description="Output file stem configured on PtFileConfig, without a directory or extension.",
        examples=["company", "user", "api_extra_fields"],
    )
    output_file_extension: str = Field(
        description="Target format's file extension, including the leading dot.",
        examples=[".py", ".ts"],
    )
    output_type: Literal["elastic", "pyarrow", "typescript"] = Field(
        description="Target output format selected when generating this file.",
        examples=["elastic", "pyarrow", "typescript"],
    )


# Keep typing.TypeAlias for Python 3.10+ library support.
PtOutputFileNameFunc: TypeAlias = Callable[[PtSchemasOutputFileNameInput], str]


def _default_schemas_output_file_name(context: PtSchemasOutputFileNameInput) -> str:
    """Build the default schemas filename for the target format.

    Examples:
        PtSchemasOutputFileNameInput(
            file_name="company",
            output_file_extension=".ts",
            output_type="typescript",
        )
            -> "typescript_schemas_company.ts"

        PtSchemasOutputFileNameInput(
            file_name="user",
            output_file_extension=".py",
            output_type="elastic",
        )
            -> "elastic_schemas_user.py"
    """
    return f"{context.output_type}_schemas_{context.file_name}{context.output_file_extension}"


class PtSchemasConfig(_FrozenPydanticModelBase):
    """Options that only apply to schema file generation."""

    output_file_name_func: Annotated[
        PtOutputFileNameFunc,
        Field(
            description="Callback returning the complete schema filename, including its extension.",
            examples=[
                'lambda context: f"{context.file_name}{context.output_file_extension}"'
            ],
        ),
        WithJsonSchema(
            {
                "type": "string",
                "description": "Python callable receiving PtSchemasOutputFileNameInput.",
            }
        ),
    ] = _default_schemas_output_file_name
