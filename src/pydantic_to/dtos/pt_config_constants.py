"""Constants-related config namespace for pydantic_to."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Annotated, Final, TypeAlias

from pydantic import Field, WithJsonSchema

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase

# Keep typing.TypeAlias (not PEP 695 `type`) for Python 3.10+ library support.
PtConstantsNameTransformOverrideFunc: TypeAlias = Callable[[str, str], str]

_INVALID_CONST_NAME_CHAR_RE: Final[re.Pattern[str]] = re.compile(r"[^A-Z0-9_]")

_CALLABLE_JSON_SCHEMA: Final[dict[str, object]] = {
    "type": "string",
    "description": "Python callable; documented as a dotted name or short label.",
}


def _default_name_transform_override_func(
    _raw_value: str, transformed_value: str
) -> str:
    """Return transformed_value unchanged when no override is configured."""
    return transformed_value


class PydanticToConstantsFileConfig(_FrozenPydanticModelBase):
    """Constants-file options nested under PydanticToFileConfig.constants_config."""

    line_length: int = Field(
        default=88,
        description=(
            "Soft wrap width for generated constants entries. When a single-line "
            "constant exceeds this length, the renderer wraps it across lines. Match "
            "the consumer formatter: 88 for Ruff/Black-style Python, 80 for frontend "
            "Prettier printWidth."
        ),
        examples=[88, 80],
        ge=1,
    )
    name_transform_override_func: Annotated[
        PtConstantsNameTransformOverrideFunc,
        Field(
            description=(
                "Optional override applied after the built-in name_transform_func. "
                "Receives the raw field path and the default-transformed constant name; "
                "return the final constant identifier. Defaults to returning "
                "transformed_value unchanged. Ignored for Enum models (member names "
                "are used)."
            ),
            examples=[
                (
                    "lambda raw, transformed: transformed.replace('USER_', '') "
                    "if raw.startswith('user_') else transformed",
                )
            ],
        ),
        WithJsonSchema(_CALLABLE_JSON_SCHEMA),
    ] = _default_name_transform_override_func

    def name_transform_func(self, field_path: str) -> str:
        """Build a CONSTANT_NAME from a field path, then apply the override.

        Uppercases the path, turns '.' into '__' for nesting, then replaces any remaining
        character that is not A-Z, 0-9, or '_' with '_'. Then calls
        name_transform_override_func with the raw path and that transformed value.

        Examples:
            user.username -> USER__USERNAME
            company.employees.full_name -> COMPANY__EMPLOYEES__FULL_NAME
            metrics[0].value -> METRICS_0___VALUE
        """
        transformed_value = field_path.upper().replace(".", "__")
        transformed_value = _INVALID_CONST_NAME_CHAR_RE.sub("_", transformed_value)
        return self.name_transform_override_func(field_path, transformed_value)
