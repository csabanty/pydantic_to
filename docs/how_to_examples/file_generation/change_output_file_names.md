<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Change the output file names for schema or constants files.

```python
from pathlib import Path

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_config import (
    PtConstantsConfig,
    PtSchemasConfig,
)


class Company(BaseModel):
    name: str


c = PtFileConfig(
    file_name="company",
    models=(Company,),
    # Changes typescript_schemas_company.ts to company.schema.ts.
    schemas_config=PtSchemasConfig(
        output_file_name_func=lambda context: f"{context.file_name}.schema{context.output_file_extension}",
    ),
    # Changes typescript_constants_company.ts to company.constants.ts.
    constants_config=PtConstantsConfig(
        output_file_name_func=lambda context: f"{context.file_name}.constants{context.output_file_extension}",
    ),
)
r = PtRunner()

# Writes schemas/company.schema.ts.
r.write_schemas((c,), Path("schemas"), PtOutputType.TYPESCRIPT)

# Writes schemas/company.constants.ts.
r.write_constants((c,), Path("schemas"), PtOutputType.TYPESCRIPT)
```
