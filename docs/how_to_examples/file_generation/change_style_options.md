<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Change style options like indentation or sorting.

Use two-space JSON indentation and sort fields alphabetically.

```python
from pathlib import Path

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_config import PtStyleConfig


class Company(BaseModel):
    name: str
    employee_count: int


c = PtFileConfig(
    file_name="company",
    models=(Company,),
    # Browse PtStyleConfig for other style options you can change.
    style_config=PtStyleConfig(json_indent=2, sort_keys=True),
)

# Writes schemas/elastic_schemas_company.py with employee_count before name.
PtRunner().write_schemas((c,), Path("schemas"), PtOutputType.ELASTIC)
```
