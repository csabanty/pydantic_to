<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Change the default mapping for string fields.

Map all Python `str` fields in this file as Elasticsearch keywords.

```python
from pathlib import Path

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_config import PtElasticConfig


class Company(BaseModel):
    name: str


c = PtFileConfig(
    file_name="company",
    models=(Company,),
    # Browse PtElasticConfig for other default mappings you can change.
    elastic_config=PtElasticConfig(default_string_mapping={"type": "keyword"}),
)

# Writes schemas/elastic_schemas_company.py with name: {"type": "keyword"}.
PtRunner().write_schemas((c,), Path("schemas"), PtOutputType.ELASTIC)
```
