"""This command demonstrates Elasticsearch schema and constant generation.

Schema and constants are written to: pydantic_to_demo/demo_schemas/
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to_demo.dtos.simple_demo_dtos import DemoCompany

_DEMO_SCHEMAS_DIR: Final[Path] = Path(__file__).resolve().parent.parent / "demo_schemas"


class GenerateSimpleTypeScriptSchemasCommand:
    """Generate TypeScript demo schemas and constants."""

    def generate_simple_typescript_schemas(
        self, *, output_dir: Path | None = None
    ) -> None:
        """Writes TypeScript schema and constants files to: pydantic_to_demo/demo_schemas/"""
        resolved_output_dir = _DEMO_SCHEMAS_DIR if output_dir is None else output_dir
        file_configs = (
            PtFileConfig(
                file_name="simple_demo",
                models=(DemoCompany,),
            ),
        )

        runner = PtRunner()

        # writes TypeScript schemas to pydantic_to_demo/demo_schemas/typescript_schemas_simple_demo.ts
        runner.write_schemas(
            file_configs,
            resolved_output_dir,
            PtOutputType.TYPESCRIPT,
        )

        # writes TypeScript constants to pydantic_to_demo/demo_schemas/typescript_constants_simple_demo.ts
        runner.write_constants(
            file_configs,
            resolved_output_dir,
            PtOutputType.TYPESCRIPT,
        )


if __name__ == "__main__":
    GenerateSimpleTypeScriptSchemasCommand().generate_simple_typescript_schemas()
