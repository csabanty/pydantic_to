"""This command demonstrates TypeScript schema and constant generation
using every PtFileConfig customization option.

Schema and constants are written to: pydantic_to_demo/demo_schemas/

This also serves as an e2e test.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any, Final

from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_config import (
    PtConstantsConfig,
    PtConstantsNameTransformInput,
    PtFieldsConfig,
    PtFieldSupplementInput,
    PtStyleConfig,
    PtTypescriptConfig,
)
from pydantic_to_demo.dtos.all_customizations_demo_dtos import (
    AllCustomizationsDemoCompany,
    AllCustomizationsDemoDataclass,
    AllCustomizationsDemoStatusEnum,
)

_DEMO_SCHEMAS_DIR: Final[Path] = Path(__file__).resolve().parent.parent / "demo_schemas"
_TYPESCRIPT_STRING_TYPE: Final[str] = "string"


def _override_constant_name(context: PtConstantsNameTransformInput) -> str:
    """Customize generated constant names to demonstrate name_transform_override_func."""
    if context.raw_value == "company_name":
        return "COMPANY_TITLE"

    return f"CUSTOM_{context.transformed_value}"


def _supplement_float_fields(
    context: PtFieldSupplementInput,
) -> Mapping[str, Any] | None:
    """Add a sibling percentile field for float fields to demonstrate field_supplement_func."""
    if context.type_hint is float:
        return {f"{context.field_name}_percentile": {"type": "float"}}

    return None


class GenerateAllCustomizationsTypeScriptSchemasCommand:
    """Generate TypeScript demo schemas and constants with all config customizations."""

    def generate_all_customizations_typescript_schemas(
        self, *, output_dir: Path | None = None
    ) -> None:
        """Writes TypeScript schema and constants files to: pydantic_to_demo/demo_schemas/"""
        resolved_output_dir = _DEMO_SCHEMAS_DIR if output_dir is None else output_dir
        file_configs = (
            PtFileConfig(
                style_config=PtStyleConfig(
                    json_indent=2,
                    sort_keys=True,
                    write_generated_timestamps=True,
                ),
                constants_config=PtConstantsConfig(
                    line_length=80,
                    name_transform_override_func=_override_constant_name,
                ),
                fields_config=PtFieldsConfig(
                    field_supplement_func=_supplement_float_fields,
                    skip_dunder_vars=False,
                    skip_non_model_fields=False,
                    skip_private_vars=False,
                    skip_protected_vars=False,
                ),
                file_name="all_customizations_demo",
                models=(
                    AllCustomizationsDemoCompany,
                    AllCustomizationsDemoDataclass,
                    AllCustomizationsDemoStatusEnum,
                ),
                typescript_config=PtTypescriptConfig(
                    default_any_type="unknown",
                    default_bool_type="boolean",
                    default_bytes_type="ReadonlyArray<number>",
                    default_callable_type="(...args: unknown[]) => unknown",
                    default_complex_type="{ real: number; imag: number }",
                    default_custom_object_type="object",
                    default_date_type="Date",
                    default_datetime_type="Date",
                    default_decimal_type="number",
                    default_dict_type="Readonly<Record<string, number>>",
                    default_float_type="number",
                    default_fraction_type=_TYPESCRIPT_STRING_TYPE,
                    default_int_type="bigint",
                    default_ip_range_type=_TYPESCRIPT_STRING_TYPE,
                    default_ip_type=_TYPESCRIPT_STRING_TYPE,
                    default_none_type="null",
                    default_pt_model_collection_type="ReadonlyArray",
                    default_pt_model_type="Readonly<Record<string, unknown>>",
                    default_string_secret_type=_TYPESCRIPT_STRING_TYPE,
                    default_string_type=_TYPESCRIPT_STRING_TYPE,
                    default_url_type=_TYPESCRIPT_STRING_TYPE,
                ),
            ),
        )

        runner = PtRunner()

        # writes TypeScript schemas to pydantic_to_demo/demo_schemas/typescript_schemas_all_customizations_demo.ts
        runner.write_schemas(
            file_configs,
            resolved_output_dir,
            PtOutputType.TYPESCRIPT,
        )

        # writes TypeScript constants to pydantic_to_demo/demo_schemas/typescript_constants_all_customizations_demo.ts
        runner.write_constants(
            file_configs,
            resolved_output_dir,
            PtOutputType.TYPESCRIPT,
        )


if __name__ == "__main__":
    GenerateAllCustomizationsTypeScriptSchemasCommand().generate_all_customizations_typescript_schemas()
