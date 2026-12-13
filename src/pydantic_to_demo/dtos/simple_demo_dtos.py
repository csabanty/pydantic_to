"""Generic demo Pydantic DTOs for pydantic_to_demo generators."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class DemoCompany(BaseModel):
    """Generic company-shaped model used by the pydantic_to demo generators."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    employee_count: int
    founded_on: date
    is_public: bool
    market_cap: Decimal | None = None
    name: str
    updated_at: datetime
    website_url: str
