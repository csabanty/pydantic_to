"""Public config DTOs for pydantic_to schema generation."""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Final, TypeAlias

from pydantic import BaseModel, Field, GetJsonSchemaHandler, WithJsonSchema
from pydantic.json_schema import JsonSchemaValue
from pydantic_core import CoreSchema

from pydantic_to.dtos.dtos_base import _FrozenPydanticModelBase
from pydantic_to.dtos.pt_config_constants import PydanticToConstantsFileConfig
from pydantic_to.dtos.pt_config_elastic import PydanticToElasticConfig
from pydantic_to.dtos.pt_config_fields import PydanticToFieldsConfig

# Dataclass classes are accepted at runtime (stdlib or Pydantic dataclasses).
# Keep typing.TypeAlias (not PEP 695 `type`) for Python 3.10+ library support.
PtModelOrEnum: TypeAlias = type[BaseModel] | type[Enum] | type[object]

_MODEL_CLASS_TUPLE_JSON_SCHEMA: Final[dict[str, object]] = {
    "type": "array",
    "items": {
        "type": "string",
        "description": (
            "Pydantic BaseModel subclass, dataclass class, or Enum class; "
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
        "write_constants": True,
        "write_schemas": True,
    },
    {
        "file_name": "api_extra_fields",
        "models": ["ApiExtraFields"],
        "constants_config": {"line_length": 80},
        "write_constants": True,
        "write_schemas": False,
    },
    {
        "file_name": "user",
        "models": ["User"],
        "constants_config": {"line_length": 80},
        "write_constants": True,
        "write_schemas": True,
    },
)


class PydanticToOutputType(Enum):
    """Target schema format written by PydanticToRunner.write_schemas_and_constants."""

    ELASTIC = "elastic"
    TYPESCRIPT = "typescript"


class PydanticToFileConfig(_FrozenPydanticModelBase):
    """Config for converting Pydantic models/enums into generated schema/constants files."""

    file_name: str = Field(
        description=(
            "Output file stem with no directory or extension. "
            "Used to generate output files like typescript_schemas_{file_name}.ts and typescript_constants_{file_name}.ts."
        ),
        examples=["user", "company", "api_extra_fields"],
    )
    models: Annotated[
        tuple[PtModelOrEnum, ...],
        WithJsonSchema(_MODEL_CLASS_TUPLE_JSON_SCHEMA),
    ] = Field(
        description=(
            "Root types to walk, in emission order. BaseModel and dataclass entries "
            "drive schema interfaces and flattened field-path constants. Enum entries "
            "emit member-name -> string-value constants only (no schemas). BaseModel, "
            "dataclass, and Enum entries may be mixed in one config. At least one "
            "entry required."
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

    constants_config: PydanticToConstantsFileConfig = Field(
        default_factory=PydanticToConstantsFileConfig,
        description=(
            "Constants-file options (e.g. line_length, name_transform_override_func). "
            "Defaults apply when omitted; pass PydanticToConstantsFileConfig(...) only to override."
        ),
    )
    elastic_config: PydanticToElasticConfig = Field(
        default_factory=PydanticToElasticConfig,
        description=(
            "Elasticsearch-specific generation options (e.g. default scalar mappings). "
            "Ignored for TypeScript output."
        ),
    )
    fields_config: PydanticToFieldsConfig = Field(
        default_factory=PydanticToFieldsConfig,
        description=(
            "Field-walk options (skip_* flags and field_supplement_func). "
            "Defaults apply when omitted; pass PydanticToFieldsConfig(...) only to override. "
            "Applies to BaseModel/dataclass fields and Enum member names "
            "(e.g. skip_protected_vars)."
        ),
    )
    write_constants: bool = Field(
        default=True,
        description=(
            "When True, generate and write a constants file for this config "
            "(e.g. elastic_constants_*.py or typescript_constants_*.ts)."
        ),
    )
    write_schemas: bool = Field(
        default=True,
        description=(
            "When True, generate and write a schemas file for this config "
            "(e.g. elastic_schemas_*.py or typescript_schemas_*.ts). "
            "Enum-only configs should set this False."
        ),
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
