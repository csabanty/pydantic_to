"""This command demonstrates TypeScript schema and constant generation
for a ridiculous number of fields types.

Schema and constants are written to: pydantic_to_demo/demo_schemas/

This also serves as an e2e test.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to_demo.dtos.all_types_demo_dtos import (
    AllTypesDemoExampleEnum,
    AllTypesDemoExampleFlag,
    AllTypesDemoExampleIntEnum,
    AllTypesDemoExampleIntFlag,
    AllTypesDemoExampleStrEnum,
)
from pydantic_to_demo.dtos.all_types_demo_dtos_dataclass import AllTypesDemoDataclass
from pydantic_to_demo.dtos.all_types_demo_dtos_pydantic import (
    AllTypesDemoModel,
    AllTypesDemoModelArbitrary,
)
from pydantic_to_demo.dtos.all_types_demo_dtos_typedict import AllTypesDemoTypedDict

_DEMO_SCHEMAS_DIR: Final[Path] = Path(__file__).resolve().parent.parent / "demo_schemas"


class GenerateAllTypesTypeScriptSchemasCommand:
    """Generate TypeScript all-types demo schemas and constants."""

    def generate_all_types_typescript_schemas(
        self, *, output_dir: Path | None = None
    ) -> None:
        """Writes TypeScript schema and constants files to: pydantic_to_demo/demo_schemas/"""
        resolved_output_dir = _DEMO_SCHEMAS_DIR if output_dir is None else output_dir
        file_configs = (
            PtFileConfig(
                file_name="all_types_demo",
                models=(
                    AllTypesDemoDataclass,
                    AllTypesDemoExampleEnum,
                    AllTypesDemoExampleFlag,
                    AllTypesDemoExampleIntEnum,
                    AllTypesDemoExampleIntFlag,
                    AllTypesDemoExampleStrEnum,
                    AllTypesDemoModel,
                    AllTypesDemoModelArbitrary,
                    AllTypesDemoTypedDict,
                ),
            ),
        )

        runner = PtRunner()

        # writes TypeScript schemas to pydantic_to_demo/demo_schemas/typescript_schemas_all_types_demo.ts
        runner.write_schemas(
            file_configs,
            resolved_output_dir,
            PtOutputType.TYPESCRIPT,
        )

        # writes TypeScript constants to pydantic_to_demo/demo_schemas/typescript_constants_all_types_demo.ts
        runner.write_constants(
            file_configs,
            resolved_output_dir,
            PtOutputType.TYPESCRIPT,
        )


if __name__ == "__main__":
    GenerateAllTypesTypeScriptSchemasCommand().generate_all_types_typescript_schemas()
