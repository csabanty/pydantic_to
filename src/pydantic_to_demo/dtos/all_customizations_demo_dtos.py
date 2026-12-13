"""Generic demo DTOs used to demonstrate all PtFileConfig customizations."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from fractions import Fraction
from ipaddress import IPv4Address, IPv4Network
from typing import Any

from pydantic import AnyUrl, BaseModel, ConfigDict, SecretStr


class AllCustomizationsDemoCompany(BaseModel):
    """Pydantic model with scalar and structured fields affected by custom config defaults."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    active: bool
    binary_value: bytes
    callback: Callable[[int], str]
    company_name: str
    complex_value: complex
    created_at: datetime
    details: AllCustomizationsDemoDetails
    details_list: list[AllCustomizationsDemoDetails]
    founded_on: date
    fraction_value: Fraction
    growth_rate: float
    host_address: IPv4Address
    host_network: IPv4Network
    market_cap: Decimal
    metrics: dict[str, float]
    missing_value: None
    opaque_value: Any
    secret_value: SecretStr
    staff_count: int
    status: AllCustomizationsDemoStatusEnum
    unstructured_value: object
    very_long_custom_field_name_for_line_wrapping: str
    website: AnyUrl


@dataclass(frozen=True, kw_only=True, slots=True)
class AllCustomizationsDemoDataclass:
    """Dataclass with protected, private, and dunder fields for skip-flag demos."""

    __dunder_tag__: str = "dunder"
    __private_code: str = "private"
    _protected_label: str = "protected"
    public_label: str


@dataclass(frozen=True, kw_only=True, slots=True)
class AllCustomizationsDemoDetails:
    """Nested dataclass demonstrating default mappings and types for structured fields."""

    verified: bool


class AllCustomizationsDemoStatusEnum(Enum):
    """Enum with a protected member to demonstrate skip_protected_vars overrides."""

    ACTIVE = "active"
    _INTERNAL = "internal"
