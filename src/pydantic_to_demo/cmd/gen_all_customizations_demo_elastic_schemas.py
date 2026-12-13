"""This command demonstrates Elasticsearch schema and constant generation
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
    PtElasticConfig,
    PtFieldsConfig,
    PtFieldSupplementInput,
    PtStyleConfig,
)
from pydantic_to_demo.dtos.all_customizations_demo_dtos import (
    AllCustomizationsDemoCompany,
    AllCustomizationsDemoDataclass,
    AllCustomizationsDemoStatusEnum,
)

_DEMO_SCHEMAS_DIR: Final[Path] = Path(__file__).resolve().parent.parent / "demo_schemas"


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


class GenerateAllCustomizationsElasticSchemasCommand:
    """Generate Elasticsearch demo schemas and constants with all config customizations."""

    def generate_all_customizations_elastic_schemas(
        self, *, output_dir: Path | None = None
    ) -> None:
        """Writes Elasticsearch schema and constants files to: pydantic_to_demo/demo_schemas/"""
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
                elastic_config=PtElasticConfig(
                    default_any_mapping={"enabled": False, "type": "object"},
                    default_bool_mapping={"index": False, "type": "boolean"},
                    default_bytes_mapping={"type": "binary"},
                    default_callable_mapping={"enabled": False, "type": "object"},
                    default_complex_mapping={"type": "keyword"},
                    default_custom_object_mapping={"enabled": False, "type": "object"},
                    default_date_mapping={"format": "strict_date", "type": "date"},
                    default_datetime_mapping={"type": "date_nanos"},
                    default_decimal_mapping={
                        "scaling_factor": 100.0,
                        "type": "scaled_float",
                    },
                    default_dict_mapping={"type": "flattened"},
                    default_float_mapping={"type": "float"},
                    default_fraction_mapping={"type": "keyword"},
                    default_int_mapping={"type": "integer"},
                    default_ip_mapping={"index": False, "type": "ip"},
                    default_ip_range_mapping={"index": False, "type": "ip_range"},
                    default_none_mapping={"enabled": False, "type": "object"},
                    default_pt_model_collection_type="object",
                    default_pt_model_mapping={"dynamic": "strict", "type": "object"},
                    default_string_mapping={"type": "keyword"},
                    default_string_secret_mapping={
                        "doc_values": False,
                        "index": False,
                        "type": "keyword",
                    },
                    default_url_mapping={"type": "keyword"},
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
            ),
        )

        runner = PtRunner()

        # writes Elasticsearch mappings to pydantic_to_demo/demo_schemas/elastic_schemas_all_customizations_demo.py
        runner.write_schemas(
            file_configs,
            resolved_output_dir,
            PtOutputType.ELASTIC,
        )

        # writes Elasticsearch constants to pydantic_to_demo/demo_schemas/elastic_constants_all_customizations_demo.py
        runner.write_constants(
            file_configs,
            resolved_output_dir,
            PtOutputType.ELASTIC,
        )


if __name__ == "__main__":
    GenerateAllCustomizationsElasticSchemasCommand().generate_all_customizations_elastic_schemas()
