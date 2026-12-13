"""This command demonstrates PyArrow schema and constant generation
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
    PtPyArrowConfig,
    PtStyleConfig,
)
from pydantic_to_demo.dtos.all_customizations_demo_dtos import (
    AllCustomizationsDemoCompany,
    AllCustomizationsDemoDataclass,
    AllCustomizationsDemoStatusEnum,
)

_DEMO_SCHEMAS_DIR: Final[Path] = Path(__file__).resolve().parent.parent / "demo_schemas"
_PYARROW_STRING_TYPE: Final[str] = "pa.string()"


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
        return {f"{context.field_name}_percentile": "pa.float64()"}

    return None


class GenerateAllCustomizationsPyArrowSchemasCommand:
    """Generate PyArrow demo schemas and constants with all config customizations."""

    def generate_all_customizations_pyarrow_schemas(
        self, *, output_dir: Path | None = None
    ) -> None:
        """Writes PyArrow schema and constants files to: pydantic_to_demo/demo_schemas/"""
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
                pyarrow_config=PtPyArrowConfig(
                    default_any_type="pa.binary()",
                    default_bool_type="pa.bool_()",
                    default_bytes_type="pa.large_binary()",
                    default_callable_type="pa.string()",
                    default_complex_type="pa.string()",
                    default_custom_object_type="pa.string()",
                    default_date_type="pa.date64()",
                    default_datetime_type="pa.timestamp('ms')",
                    default_decimal_type="pa.decimal128(18, 2)",
                    default_dict_type="pa.map_(pa.string(), pa.float64())",
                    default_float_type="pa.float32()",
                    default_fraction_type=_PYARROW_STRING_TYPE,
                    default_int_type="pa.int32()",
                    default_ip_range_type=_PYARROW_STRING_TYPE,
                    default_ip_type=_PYARROW_STRING_TYPE,
                    default_none_type="pa.null()",
                    default_pt_model_collection_type="large_list",
                    default_pt_model_type="pa.struct([])",
                    default_string_secret_type=_PYARROW_STRING_TYPE,
                    default_string_type=_PYARROW_STRING_TYPE,
                    default_time_type="pa.time32('s')",
                    default_timedelta_type="pa.duration('ms')",
                    default_url_type=_PYARROW_STRING_TYPE,
                ),
            ),
        )

        runner = PtRunner()

        # writes PyArrow schemas to pydantic_to_demo/demo_schemas/pyarrow_schemas_all_customizations_demo.py
        runner.write_schemas(
            file_configs,
            resolved_output_dir,
            PtOutputType.PYARROW,
        )

        # writes PyArrow constants to pydantic_to_demo/demo_schemas/pyarrow_constants_all_customizations_demo.py
        runner.write_constants(
            file_configs,
            resolved_output_dir,
            PtOutputType.PYARROW,
        )


if __name__ == "__main__":
    GenerateAllCustomizationsPyArrowSchemasCommand().generate_all_customizations_pyarrow_schemas()
