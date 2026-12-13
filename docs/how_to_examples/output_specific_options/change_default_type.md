<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Change the default type for date fields.

Use TypeScript `Date` instead of the default `string` for Python `date` fields.

```python
from datetime import date
from pathlib import Path

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_config import PtTypescriptConfig


class Company(BaseModel):
    founded_on: date


c = PtFileConfig(
    file_name="company",
    models=(Company,),
    # Browse PtTypescriptConfig for other default types you can change.
    typescript_config=PtTypescriptConfig(default_date_type="Date"),
)

# Writes schemas/typescript_schemas_company.ts with founded_on: Date;
PtRunner().write_schemas((c,), Path("schemas"), PtOutputType.TYPESCRIPT)
```
