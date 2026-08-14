from __future__ import annotations

import importlib

import pytest

from src.research.temporal_stability.primitive_contract_domain import (
    PrimitiveId,
)


MODULE = (
    "src.research.temporal_stability."
    "primitive_execution_package_identity"
)

PUBLIC_API = (
    "get_execution_package_identity",
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"package identity boundary is missing: {error}"
        )


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_package_identity_boundary_exists_before_green() -> None:
    _module()


def test_package_identity_is_deterministic_boundary() -> None:
    module = _module()

    with pytest.raises(TypeError):
        module.get_execution_package_identity(
            result=object(),
            audit=object(),
            trace=object(),
        )
