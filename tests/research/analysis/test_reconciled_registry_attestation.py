from __future__ import annotations

from dataclasses import FrozenInstanceError, replace

import pytest

from src.research.analysis.reconciled_registry_attestation import (
    verify_reconciled_registry,
)
from src.research.analysis.registry_reconciliation import (
    RegistryReconciler,
)
from tests.research.analysis.test_registry_reconciliation import (
    _authority,
    _registry,
    _sha,
)


def test_reconciler_constructs_and_verifies_deterministic_attestation(
) -> None:
    registry = _registry()
    authority = _authority(registry)

    first = RegistryReconciler().reconcile_successfully(
        registry=registry, authority=authority
    )
    second = RegistryReconciler().reconcile_successfully(
        registry=registry, authority=authority
    )

    assert first == second
    assert verify_reconciled_registry(first) is first
    with pytest.raises(FrozenInstanceError):
        first.registry_aggregate_identity = _sha("9")  # type: ignore[misc]


@pytest.mark.parametrize(
    "field",
    (
        "registry_aggregate_identity",
        "authority_inventory_identity",
        "attested_reconciliation_identity",
        "reconciled_registry_identity",
    ),
)
def test_verifier_rejects_broken_attestation_identity(
    field: str,
) -> None:
    registry = _registry()
    attestation = RegistryReconciler().reconcile_successfully(
        registry=registry,
        authority=_authority(registry),
    )
    object.__setattr__(attestation, field, _sha("9"))

    with pytest.raises(ValueError):
        verify_reconciled_registry(attestation)


def test_attestation_rejects_registry_or_authority_mismatch() -> None:
    registry = _registry()
    authority = _authority(registry)
    changed_registry = replace(registry, disposition_records=())
    with pytest.raises(ValueError):
        RegistryReconciler().reconcile_successfully(
            registry=changed_registry, authority=authority
        )

    changed_authority = replace(
        authority,
        evaluated_nonvalidated_candidate_identities=(),
    )
    with pytest.raises(ValueError):
        RegistryReconciler().reconcile_successfully(
            registry=registry, authority=changed_authority
        )


def test_attestation_rejects_failed_or_inconsistent_report_state() -> None:
    registry = _registry()
    attestation = RegistryReconciler().reconcile_successfully(
        registry=registry, authority=_authority(registry)
    )
    object.__setattr__(
        attestation.reconciliation_report, "reconciled", False
    )
    with pytest.raises(ValueError):
        verify_reconciled_registry(attestation)


def test_attestation_rejects_unsupported_version() -> None:
    registry = _registry()
    attestation = RegistryReconciler().reconcile_successfully(
        registry=registry, authority=_authority(registry)
    )
    object.__setattr__(
        attestation, "attestation_contract_version", 999
    )
    with pytest.raises(ValueError, match="version"):
        verify_reconciled_registry(attestation)


def test_no_public_success_boolean_can_construct_attestation() -> None:
    registry = _registry()
    with pytest.raises(TypeError):
        RegistryReconciler().reconcile_successfully(  # type: ignore[call-arg]
            registry=registry,
            authority=_authority(registry),
            reconciled=True,
        )
