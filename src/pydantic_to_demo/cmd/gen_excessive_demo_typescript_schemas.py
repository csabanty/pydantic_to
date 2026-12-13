"""This command demonstrates TypeScript schema and constant generation
for a variety of non-simple field types including:

-nesting
-recursive
-Self
-unions

and many others.

Schema and constants are written to: pydantic_to_demo/demo_schemas/

This also serves as an e2e test.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to_demo.dtos.excessive_demo_dtos import (
    ExcessiveDemoIntEnum,
    ExcessiveDemoPlainEnum,
    ExcessiveDemoStrEnum,
)
from pydantic_to_demo.dtos.excessive_demo_dtos_dataclass import (
    ExcessiveDemoPydanticDataclass,
    ExcessiveDemoStdDataclass,
)
from pydantic_to_demo.dtos.excessive_demo_dtos_pydantic import ExcessiveDemoModel
from pydantic_to_demo.dtos.excessive_demo_dtos_typedict import ExcessiveDemoTypedDict

_DEMO_SCHEMAS_DIR: Final[Path] = Path(__file__).resolve().parent.parent / "demo_schemas"


class GenerateExcessiveTypeScriptSchemasCommand:
    """Generate TypeScript excessive e2e demo schemas and constants."""

    def generate_excessive_typescript_schemas(
        self, *, output_dir: Path | None = None
    ) -> None:
        """Writes TypeScript schema and constants files to: pydantic_to_demo/demo_schemas/"""
        resolved_output_dir = _DEMO_SCHEMAS_DIR if output_dir is None else output_dir
        file_configs = (
            PtFileConfig(
                file_name="excessive_demo",
                models=(
                    ExcessiveDemoIntEnum,
                    ExcessiveDemoModel,
                    ExcessiveDemoPlainEnum,
                    ExcessiveDemoPydanticDataclass,
                    ExcessiveDemoStdDataclass,
                    ExcessiveDemoStrEnum,
                    ExcessiveDemoTypedDict,
                ),
            ),
        )

        runner = PtRunner()

        # writes TypeScript schemas to pydantic_to_demo/demo_schemas/typescript_schemas_excessive_demo.ts
        runner.write_schemas(
            file_configs,
            resolved_output_dir,
            PtOutputType.TYPESCRIPT,
        )

        # writes TypeScript constants to pydantic_to_demo/demo_schemas/typescript_constants_excessive_demo.ts
        runner.write_constants(
            file_configs,
            resolved_output_dir,
            PtOutputType.TYPESCRIPT,
        )


if __name__ == "__main__":
    GenerateExcessiveTypeScriptSchemasCommand().generate_excessive_typescript_schemas()
