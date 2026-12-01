"""Factories for pydantic_to_demo test fixtures."""

from __future__ import annotations

from collections.abc import Callable
from contextlib import AbstractContextManager, nullcontext
from pathlib import Path
from typing import Final, TypeVar

from pydantic_to_demo.cmd import (
    gen_excessive_demo_elastic_schemas,
    gen_excessive_demo_typescript_schemas,
    gen_simple_demo_elastic_schemas,
    gen_simple_demo_typescript_schemas,
)

# Keep typing.TypeVar (not PEP 695 type params) for Python 3.10+ library support.
_TFixture = TypeVar("_TFixture")

_EXPECTED_DEMO_SCHEMAS_DIR: Final[Path] = (
    Path(__file__).resolve().parent / "expected_demo_schemas"
)

_EXPECTED_EXCESSIVE_ELASTIC_DEMO_FILES: Final[frozenset[str]] = frozenset(
    {
        "elastic_constants_excessive_demo.py",
        "elastic_schemas_excessive_demo.py",
    }
)

_EXPECTED_EXCESSIVE_TYPESCRIPT_DEMO_FILES: Final[frozenset[str]] = frozenset(
    {
        "typescript_constants_excessive_demo.ts",
        "typescript_schemas_excessive_demo.ts",
    }
)

_EXPECTED_ELASTIC_DEMO_FILES: Final[frozenset[str]] = frozenset(
    {
        "elastic_constants_demo_company.py",
        "elastic_schemas_demo_company.py",
    }
)

_EXPECTED_TYPESCRIPT_DEMO_FILES: Final[frozenset[str]] = frozenset(
    {
        "typescript_constants_demo_company.ts",
        "typescript_schemas_demo_company.ts",
    }
)


def _yield_fixture_unpatched(
    factory: Callable[[], _TFixture],
) -> AbstractContextManager[_TFixture]:
    """Context manager with no teardown for simple stateless factories."""
    return nullcontext(factory())


class TestGenExcessiveDemoElasticSchemasCommandFactory:
    """Factory for GenExcessiveDemoElasticSchemasCommand instances used in tests."""

    @classmethod
    def expected_demo_files(cls) -> frozenset[str]:
        """Return the excessive elastic demo filenames written by the generator."""
        return _EXPECTED_EXCESSIVE_ELASTIC_DEMO_FILES

    @classmethod
    def expected_demo_schemas_dir(cls) -> Path:
        """Return the directory of committed exact-output elastic/TS fixtures."""
        return _EXPECTED_DEMO_SCHEMAS_DIR

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[
        gen_excessive_demo_elastic_schemas.GenExcessiveDemoElasticSchemasCommand
    ]:
        """Yield a GenExcessiveDemoElasticSchemasCommand instance."""
        return _yield_fixture_unpatched(
            gen_excessive_demo_elastic_schemas.GenExcessiveDemoElasticSchemasCommand
        )


class TestGenExcessiveDemoTypeScriptSchemasCommandFactory:
    """Factory for GenExcessiveDemoTypeScriptSchemasCommand instances used in tests."""

    @classmethod
    def expected_demo_files(cls) -> frozenset[str]:
        """Return the excessive TypeScript demo filenames written by the generator."""
        return _EXPECTED_EXCESSIVE_TYPESCRIPT_DEMO_FILES

    @classmethod
    def expected_demo_schemas_dir(cls) -> Path:
        """Return the directory of committed exact-output elastic/TS fixtures."""
        return _EXPECTED_DEMO_SCHEMAS_DIR

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[
        gen_excessive_demo_typescript_schemas.GenExcessiveDemoTypeScriptSchemasCommand
    ]:
        """Yield a GenExcessiveDemoTypeScriptSchemasCommand instance."""
        return _yield_fixture_unpatched(
            gen_excessive_demo_typescript_schemas.GenExcessiveDemoTypeScriptSchemasCommand
        )


class TestGenSimpleDemoElasticSchemasCommandFactory:
    """Factory for GenSimpleDemoElasticSchemasCommand instances used in tests."""

    @classmethod
    def expected_demo_files(cls) -> frozenset[str]:
        """Return the elastic demo filenames written by the generator."""
        return _EXPECTED_ELASTIC_DEMO_FILES

    @classmethod
    def expected_demo_schemas_dir(cls) -> Path:
        """Return the directory of committed exact-output elastic/TS fixtures."""
        return _EXPECTED_DEMO_SCHEMAS_DIR

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[
        gen_simple_demo_elastic_schemas.GenSimpleDemoElasticSchemasCommand
    ]:
        """Yield a GenSimpleDemoElasticSchemasCommand instance."""
        return _yield_fixture_unpatched(
            gen_simple_demo_elastic_schemas.GenSimpleDemoElasticSchemasCommand
        )


class TestGenSimpleDemoTypeScriptSchemasCommandFactory:
    """Factory for GenSimpleDemoTypeScriptSchemasCommand instances used in tests."""

    @classmethod
    def expected_demo_files(cls) -> frozenset[str]:
        """Return the TypeScript demo filenames written by the generator."""
        return _EXPECTED_TYPESCRIPT_DEMO_FILES

    @classmethod
    def expected_demo_schemas_dir(cls) -> Path:
        """Return the directory of committed exact-output elastic/TS fixtures."""
        return _EXPECTED_DEMO_SCHEMAS_DIR

    @classmethod
    def yield_fixture_unpatched(
        cls,
    ) -> AbstractContextManager[
        gen_simple_demo_typescript_schemas.GenSimpleDemoTypeScriptSchemasCommand
    ]:
        """Yield a GenSimpleDemoTypeScriptSchemasCommand instance."""
        return _yield_fixture_unpatched(
            gen_simple_demo_typescript_schemas.GenSimpleDemoTypeScriptSchemasCommand
        )
