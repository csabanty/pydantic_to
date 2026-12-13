<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Add custom fields to your schemas that don't exist on the Python models.

Add a sibling field to the Elasticsearch mapping without changing the Python model.

```python
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_config import (
    PtFieldSupplementInput,
    PtFieldsConfig,
)


class Company(BaseModel):
    name: str


def _supplement_name(context: PtFieldSupplementInput) -> Mapping[str, Any] | None:
    if context.field_name == "name":
        return {"name_search": {"type": "text"}}

    return None


c = PtFileConfig(
    file_name="company",
    models=(Company,),
    fields_config=PtFieldsConfig(field_supplement_func=_supplement_name),
)

# Writes schemas/elastic_schemas_company.py with name_search: {"type": "text"}.
PtRunner().write_schemas((c,), Path("schemas"), PtOutputType.ELASTIC)
```
