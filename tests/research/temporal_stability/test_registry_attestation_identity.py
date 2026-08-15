from __future__ import annotations

import importlib

import pytest


MODULE = (
    "src.research.temporal_stability."
    "registry_attestation_identity"
)

PUBLIC_API = (
    "get_registry_attestation_identity",
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"registry attestation identity boundary is missing: {error}"
        )


def _identity(**changes: object) -> str:
    values = {
        "artifact_identity": "sha256:" + "a" * 64,
        "registry_version": 1,
        "registry_authority_identity": "sha256:" + "b" * 64,
        "primitive_inventory_identity": "sha256:" + "c" * 64,
        "primitive_ids": (
            "COMPARE_SCALAR",
            "COUNT_ROWS",
        ),
    }
    values.update(changes)
    return _module().get_registry_attestation_identity(**values)


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_registry_attestation_identity_is_deterministic() -> None:
    assert _identity() == _identity()


def test_registry_attestation_identity_is_sensitive_to_preimage() -> None:
    assert _identity(
        artifact_identity="sha256:" + "d" * 64,
    ) != _identity()

    assert _identity(
        primitive_inventory_identity="sha256:" + "e" * 64,
    ) != _identity()


def test_registry_attestation_identity_is_canonical_sha256() -> None:
    identity = _identity()

    assert type(identity) is str
    assert identity.startswith("sha256:")
    assert len(identity) == len("sha256:") + 64
