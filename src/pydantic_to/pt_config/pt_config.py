"""Public config DTOs for pydantic_to schema generation."""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Final

from pydantic import (
    BaseModel,
    Field,
    GetJsonSchemaHandler,
    WithJsonSchema,
)
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import CoreSchema

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from pydantic_to.pt_config.pt_config_constants import PtConstantsConfig
from pydantic_to.pt_config.pt_config_elastic import PtElasticConfig
from pydantic_to.pt_config.pt_config_fields import PtFieldsConfig
from pydantic_to.pt_config.pt_config_pyarrow import PtPyArrowConfig
from pydantic_to.pt_config.pt_config_schemas import PtSchemasConfig
from pydantic_to.pt_config.pt_config_style import PtStyleConfig
from pydantic_to.pt_config.pt_config_typescript import PtTypescriptConfig

_MODEL_CLASS_TUPLE_JSON_SCHEMA: Final[dict[str, object]] = {
    "type": "array",
    "items": {
        "type": "string",
        "description": (
            "Pydantic BaseModel subclass, dataclass, TypedDict, or Enum class; "
            "documented as the class name."
        ),
    },
    "examples": [
        ["User"],
        ["Company"],
        [
            "User",
            "UserCreate",
            "UserUpdate",
            "UserAddress",
        ],
    ],
    "minItems": 1,
}

_FILE_CONFIG_JSON_SCHEMA_EXAMPLES: Final[tuple[dict[str, object], ...]] = (
    {
        "file_name": "company",
        "models": ["Company"],
    },
    {
        "file_name": "api_extra_fields",
        "models": ["ApiExtraFields"],
        "constants_config": {"line_length": 80},
    },
    {
        "file_name": "user",
        "models": ["User"],
        "constants_config": {"line_length": 80},
    },
)


class PtOutputType(Enum):
    """Target schema format written by PtRunner."""

    ELASTIC = "elastic"
    """Elasticsearch mappings and constants."""

    PYARROW = "pyarrow"
    """PyArrow schemas and constants."""

    TYPESCRIPT = "typescript"
    """TypeScript interfaces and constants."""


class PtFileConfig(_FrozenPydanticModelBase):
    """Represents a constants or schema file that's written to or generated."""

    file_name: str = Field(
        description=(
            "Used to generate output files like `typescript_schemas_{file_name}.ts` and `typescript_constants_{file_name}.ts`. "
            "file_name should have no directory or extension."
        ),
        examples=["user", "company", "api_extra_fields"],
    )
    models: Annotated[
        tuple[type[BaseModel | Enum | object], ...],
        WithJsonSchema(_MODEL_CLASS_TUPLE_JSON_SCHEMA),
    ] = Field(
        description=(
            "Pydantic model, dataclass, TypedDict, or Enum entries to add to this file."
        ),
        examples=[
            ("User",),
            ("Company",),
            (
                "User",
                "UserCreate",
                "UserUpdate",
                "UserAddress",
            ),
        ],
        min_length=1,
    )

    constants_config: PtConstantsConfig = Field(
        default_factory=PtConstantsConfig,
        description=(
            "Optional config to customize output for constants files or content."
        ),
    )
    elastic_config: PtElasticConfig = Field(
        default_factory=PtElasticConfig,
        description=("Optional config for Elasticsearch-specific options or defaults."),
    )
    fields_config: PtFieldsConfig = Field(
        default_factory=PtFieldsConfig,
        description=(
            "Optional config to skip or supplement output for specific fields."
        ),
    )
    pyarrow_config: PtPyArrowConfig = Field(
        default_factory=PtPyArrowConfig,
        description="Optional config to customize PyArrow output.",
    )
    schemas_config: PtSchemasConfig = Field(
        default_factory=PtSchemasConfig,
        description="Optional config to customize output for schema files.",
    )
    style_config: PtStyleConfig = Field(
        default_factory=PtStyleConfig,
        description="Optional config to custom style options like indent size and field sorting.",
    )
    typescript_config: PtTypescriptConfig = Field(
        default_factory=PtTypescriptConfig,
        description="Optional config to customize TypeScript output.",
    )

    @classmethod
    def __get_pydantic_json_schema__(
        cls,
        core_schema: CoreSchema,
        handler: GetJsonSchemaHandler,
    ) -> JsonSchemaValue:
        """Attach docs examples without redefining model_config on this DTO."""
        json_schema = handler(core_schema)
        json_schema["examples"] = list(_FILE_CONFIG_JSON_SCHEMA_EXAMPLES)
        return json_schema
