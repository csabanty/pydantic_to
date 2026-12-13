<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Adjust the names of constant variables.

Prefix generated constant names with `FIELD_`.

```python
from pathlib import Path

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_config import PtConstantsConfig


class Company(BaseModel):
    name: str


c = PtFileConfig(
    file_name="company",
    models=(Company,),
    constants_config=PtConstantsConfig(
        name_transform_override_func=lambda context: f"FIELD_{context.transformed_value}",
    ),
)

# Writes schemas/typescript_constants_company.ts with FIELD_NAME: 'name'.
PtRunner().write_constants((c,), Path("schemas"), PtOutputType.TYPESCRIPT)
```
