"""Constants-related config namespace for pydantic_to."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Annotated, Final, Literal, TypeAlias

from pydantic import Field, WithJsonSchema

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase


class PtConstantsNameTransformInput(_FrozenPydanticModelBase):
    """Input context for `PtConstantsConfig.name_transform_override_func`."""

    raw_value: str = Field(
        description="Original dotted field path before constant-name normalization, available for custom transformations.",
        examples=["user.username", "company.employees.full_name", "metrics[0].value"],
    )
    transformed_value: str = Field(
        description="Constant name after uppercasing, replacing dots with double underscores, and replacing invalid characters with underscores.",
        examples=[
            "USER__USERNAME",
            "COMPANY__EMPLOYEES__FULL_NAME",
            "METRICS_0___VALUE",
        ],
    )


class PtConstantsOutputFileNameInput(_FrozenPydanticModelBase):
    """Input context for `PtConstantsConfig.output_file_name_func`."""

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


# Keep typing.TypeAlias (not PEP 695 `type`) for Python 3.10+ library support.
PtConstantsNameTransformOverrideFunc: TypeAlias = Callable[
    [PtConstantsNameTransformInput], str
]

PtOutputFileNameFunc: TypeAlias = Callable[[PtConstantsOutputFileNameInput], str]

_INVALID_CONST_NAME_CHAR_RE: Final[re.Pattern[str]] = re.compile(r"[^A-Z0-9_]")

_CALLABLE_JSON_SCHEMA: Final[dict[str, object]] = {
    "type": "string",
    "description": "Python callable; documented as a dotted name or short label.",
}


def _default_constants_output_file_name(context: PtConstantsOutputFileNameInput) -> str:
    """Build the default constants filename for the target format.

    Examples:
        PtConstantsOutputFileNameInput(
            file_name="company",
            output_file_extension=".ts",
            output_type="typescript",
        )
            -> "typescript_constants_company.ts"

        PtConstantsOutputFileNameInput(
            file_name="user",
            output_file_extension=".py",
            output_type="elastic",
        )
            -> "elastic_constants_user.py"
    """
    return f"{context.output_type}_constants_{context.file_name}{context.output_file_extension}"


def _default_name_transform_override_func(
    context: PtConstantsNameTransformInput,
) -> str:
    """Return the normalized constant name without further changes.

    Examples:
        PtConstantsNameTransformInput(
            raw_value="user.username",
            transformed_value="USER__USERNAME",
        )
            -> "USER__USERNAME"

        PtConstantsNameTransformInput(
            raw_value="metrics[0].value",
            transformed_value="METRICS_0___VALUE",
        )
            -> "METRICS_0___VALUE"
    """
    return context.transformed_value


class PtConstantsConfig(_FrozenPydanticModelBase):
    """Options that only apply to constants file generation."""

    line_length: int = Field(
        default=88,
        description=(
            "Soft wrap width for generated constants entries. When a single-line "
            "constant exceeds this length, the renderer wraps it across lines. "
        ),
        examples=[88, 80],
        ge=1,
    )
    name_transform_override_func: Annotated[
        PtConstantsNameTransformOverrideFunc,
        Field(
            description=(
                "Optional override applied after the built-in name_transform_func. "
                "Use this to customize the variable names generated."
            ),
            examples=[
                (
                    (
                        "lambda context: context.transformed_value.replace('USER_', '') "
                        "if context.raw_value.startswith('user_') else context.transformed_value"
                    ),
                )
            ],
        ),
        WithJsonSchema(_CALLABLE_JSON_SCHEMA),
    ] = _default_name_transform_override_func

    output_file_name_func: Annotated[
        PtOutputFileNameFunc,
        Field(
            description="Callback returning the complete constants filename, including its extension.",
            examples=[
                'lambda context: f"{context.file_name}{context.output_file_extension}"'
            ],
        ),
        WithJsonSchema(_CALLABLE_JSON_SCHEMA),
    ] = _default_constants_output_file_name

    def name_transform_func(self, field_path: str) -> str:
        """Build a CONSTANT_NAME from field_path, then apply name_transform_override_func.

        This is used to make variable-friendly constant names like
        `USER__USERNAME` for `user.username`.

        By default, this uppercases field_path, turns '.' into '__',
        and replaces other invalid characters with '_'.

        Args:
            field_path: Dotted field path from model traversal, e.g. 'user.username'.

        Returns:
            Constant identifier after normalization and any configured override.

        Examples:
            >>> from pydantic_to.pt_config import PtConstantsConfig

            >>> config = PtConstantsConfig()
            >>> config.name_transform_func("user.username")
            'USER__USERNAME'

            >>> config.name_transform_func("metrics[0].value")
            'METRICS_0___VALUE'
        """
        transformed_value = field_path.upper().replace(".", "__")
        transformed_value = _INVALID_CONST_NAME_CHAR_RE.sub("_", transformed_value)
        return self.name_transform_override_func(
            PtConstantsNameTransformInput(
                raw_value=field_path, transformed_value=transformed_value
            )
        )
