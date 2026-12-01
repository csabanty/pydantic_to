"""Writes Elasticsearch schema and constants files to: pydantic_to_demo/demo_schemas/"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from pydantic_to import PydanticToFileConfig, PydanticToOutputType, PydanticToRunner
from pydantic_to_demo.demo_dtos import DemoCompany

_DEMO_SCHEMAS_DIR: Final[Path] = Path(__file__).resolve().parent.parent / "demo_schemas"


class GenSimpleDemoElasticSchemasCommand:
    """Generate Elasticsearch demo schemas via pydantic_to."""

    def generate_simple_demo_elastic_schemas(
        self, *, output_dir: Path | None = None
    ) -> None:
        """Writes Elasticsearch schema and constants files to: pydantic_to_demo/demo_schemas/"""
        resolved_output_dir = (
            output_dir if output_dir is not None else _DEMO_SCHEMAS_DIR
        )
        pt_file_configs = (
            PydanticToFileConfig(
                file_name="demo_company",
                models=(DemoCompany,),
            ),
        )
        PydanticToRunner().write_schemas_and_constants(
            pt_file_configs,
            resolved_output_dir,
            PydanticToOutputType.ELASTIC,
        )


if __name__ == "__main__":
    GenSimpleDemoElasticSchemasCommand().generate_simple_demo_elastic_schemas()
