from __future__ import annotations

import copy
from dataclasses import replace

import pytest

from src.research.analysis.registry_attestation_identity import (
    compute_attested_reconciliation_identity,
    compute_authority_inventory_identity,
    compute_reconciled_registry_identity,
    compute_registry_aggregate_identity,
)
from tests.research.analysis.test_registry_reconciliation import (
    _authority,
    _registry,
    _sha,
)


def test_all_attestation_identities_are_deterministic() -> None:
    registry = _registry()
    authority = _authority(registry)
    aggregate = compute_registry_aggregate_identity(registry)
    inventory = compute_authority_inventory_identity(authority)
    attested = compute_attested_reconciliation_identity(
        registry_aggregate_identity=aggregate,
        authority_inventory_identity=inventory,
        phase_3_report_identity=_sha("1"),
        report_summary={"relationship_count": 2},
    )

    assert aggregate == compute_registry_aggregate_identity(registry)
    assert inventory == compute_authority_inventory_identity(authority)
    assert attested == compute_attested_reconciliation_identity(
        registry_aggregate_identity=aggregate,
        authority_inventory_identity=inventory,
        phase_3_report_identity=_sha("1"),
        report_summary={"relationship_count": 2},
    )
    assert compute_reconciled_registry_identity(
        registry_aggregate_identity=aggregate,
        authority_inventory_identity=inventory,
        attested_reconciliation_identity=attested,
    ) == compute_reconciled_registry_identity(
        registry_aggregate_identity=aggregate,
        authority_inventory_identity=inventory,
        attested_reconciliation_identity=attested,
    )


def test_aggregate_identity_is_order_independent_and_sensitive() -> None:
    registry = _registry()
    reordered = replace(
        registry,
        disposition_records=tuple(
            reversed(registry.disposition_records)
        ),
    )
    assert compute_registry_aggregate_identity(
        registry
    ) == compute_registry_aggregate_identity(reordered)

    changed = replace(registry, disposition_records=())
    assert compute_registry_aggregate_identity(
        registry
    ) != compute_registry_aggregate_identity(changed)


def test_aggregate_rejects_duplicate_commitment() -> None:
    registry = _registry()
    with pytest.raises(ValueError, match="duplicate"):
        compute_registry_aggregate_identity(
            replace(
                registry,
                disposition_records=registry.disposition_records * 2,
            )
        )


def test_authority_identity_is_order_independent_and_sensitive() -> None:
    registry = _registry()
    authority = _authority(registry)
    reordered = copy.deepcopy(authority)
    object.__setattr__(
        reordered,
        "expected_relationships",
        tuple(reversed(authority.expected_relationships)),
    )
    assert compute_authority_inventory_identity(
        authority
    ) == compute_authority_inventory_identity(reordered)

    changed = replace(
        authority.expected_relationships[0],
        relationship_authority_identity=_sha("9"),
    )
    changed_authority = replace(
        authority,
        expected_relationships=(
            changed,
            *authority.expected_relationships[1:],
        ),
    )
    assert compute_authority_inventory_identity(
        authority
    ) != compute_authority_inventory_identity(changed_authority)


def test_attested_and_reconciled_identities_are_input_sensitive() -> None:
    arguments = {
        "registry_aggregate_identity": _sha("1"),
        "authority_inventory_identity": _sha("2"),
        "phase_3_report_identity": _sha("3"),
        "report_summary": {"relationship_count": 2},
    }
    baseline = compute_attested_reconciliation_identity(**arguments)
    assert baseline != compute_attested_reconciliation_identity(
        **{**arguments, "phase_3_report_identity": _sha("4")}
    )
    assert compute_reconciled_registry_identity(
        registry_aggregate_identity=_sha("1"),
        authority_inventory_identity=_sha("2"),
        attested_reconciliation_identity=baseline,
    ) != compute_reconciled_registry_identity(
        registry_aggregate_identity=_sha("9"),
        authority_inventory_identity=_sha("2"),
        attested_reconciliation_identity=baseline,
    )
