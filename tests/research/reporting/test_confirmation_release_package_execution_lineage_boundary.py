from __future__ import annotations

import inspect

import pytest

from src.research.reporting.confirmation_release_package import (
    compute_confirmation_release_package_identity,
)
from src.research.reporting.confirmation_release_package_verifier import (
    verify_confirmation_release_package_identity,
)


_PACKAGE_FACTS = {
    "release_identity": "sha256:" + "1" * 64,
    "release_attestation_identity": "sha256:" + "2" * 64,
    "publication_identity": "sha256:" + "3" * 64,
    "result_identity": "sha256:" + "4" * 64,
}


def test_release_package_identity_requires_release_execution_lineage() -> None:
    compute_parameters = inspect.signature(
        compute_confirmation_release_package_identity
    ).parameters
    verifier_parameters = inspect.signature(
        verify_confirmation_release_package_identity
    ).parameters

    assert "release_execution_bridge_identity" in compute_parameters
    assert "release_execution_bridge_identity" in verifier_parameters


def test_release_package_identity_changes_with_release_execution_lineage() -> None:
    first = compute_confirmation_release_package_identity(
        release_execution_bridge_identity="sha256:" + "5" * 64,
        **_PACKAGE_FACTS,
    )
    changed = compute_confirmation_release_package_identity(
        release_execution_bridge_identity="sha256:" + "6" * 64,
        **_PACKAGE_FACTS,
    )

    assert first != changed


def test_release_package_verifier_rejects_mutated_execution_lineage() -> None:
    package_identity = compute_confirmation_release_package_identity(
        release_execution_bridge_identity="sha256:" + "5" * 64,
        **_PACKAGE_FACTS,
    )

    with pytest.raises(ValueError, match="package identity"):
        verify_confirmation_release_package_identity(
            package_identity=package_identity,
            release_execution_bridge_identity="sha256:" + "6" * 64,
            **_PACKAGE_FACTS,
        )
