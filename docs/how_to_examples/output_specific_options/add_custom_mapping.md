<!-- Avoid H1 (MD041) to make the breadcrumb link a little smaller. -->

<!-- markdownlint-configure-file {"MD041": {"level": 2}} -->

## [How To:](../../examples.md#how-to) Add a custom mapping for a field.

Map a latitude/longitude string as `geo_point` so Elasticsearch can search for nearby locations.

```python
from pathlib import Path
from typing import Annotated, Any

from typing_extensions import TypeForm

from pydantic import BaseModel
from pydantic_to import PtFileConfig, PtOutputType, PtRunner
from pydantic_to.pt_custom_annotations import PtCustomElasticAnnotation


class LocationMapping(PtCustomElasticAnnotation):
    python_type = str

    @classmethod
    def get_new_default_mapping(cls, type_hint: TypeForm[object]) -> dict[str, Any]:
        # Replace the entire default mapping for fields using this annotation.
        return {"type": "geo_point"}


class Company(BaseModel):
    # A value like "40.7128,-74.0060" becomes a searchable location instead of ordinary text.
    location: Annotated[str, LocationMapping]


c = PtFileConfig(file_name="company", models=(Company,))

# Writes schemas/elastic_schemas_company.py with location: {"type": "geo_point"}.
PtRunner().write_schemas((c,), Path("schemas"), PtOutputType.ELASTIC)
```
