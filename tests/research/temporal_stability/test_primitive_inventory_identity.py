from __future__ import annotations

import importlib

import pytest


MODULE = (
    "src.research.temporal_stability."
    "primitive_inventory_identity"
)

PUBLIC_API = (
    "get_primitive_inventory_identity",
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"primitive inventory identity boundary is missing: {error}"
        )


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_primitive_inventory_identity_boundary_exists_before_green() -> None:
    module = _module()
    assert callable(module.get_primitive_inventory_identity)
