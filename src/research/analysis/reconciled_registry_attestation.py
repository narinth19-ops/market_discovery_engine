from __future__ import annotations

from dataclasses import dataclass

from src.research.analysis.registry_attestation_identity import (
    AUTHORITY_INVENTORY_IDENTITY_CONTRACT_VERSION,
    RECONCILIATION_IDENTITY_CONTRACT_VERSION,
    RECONCILED_REGISTRY_ATTESTATION_CONTRACT_VERSION,
    REGISTRY_AGGREGATE_IDENTITY_CONTRACT_VERSION,
    compute_attested_reconciliation_identity,
    compute_authority_inventory_identity,
    compute_reconciled_registry_identity,
    compute_registry_aggregate_identity,
)
from src.research.analysis.registry_disposition_builder import (
    RegistryDispositionRegistry,
)


_CONSTRUCTION_TOKEN = object()


def _summary(report: object) -> dict[str, int]:
    return {
        name: getattr(report, name)
        for name in (
            "validated_candidate_count",
            "evaluated_nonvalidated_candidate_count",
            "disposition_count",
            "relationship_count",
            "evidence_reference_count",
            "unique_evidence_binding_count",
            "unique_registry_record_count",
            "mandatory_complete_relationship_count",
        )
    }


@dataclass(frozen=True)
class ReconciledRegistry:
    registry: RegistryDispositionRegistry
    reconciliation_report: object
    registry_aggregate_identity: str
    authority_inventory_identity: str
    phase_3_report_identity: str
    attested_reconciliation_identity: str
    reconciled_registry_identity: str
    registry_aggregate_contract_version: int
    authority_inventory_contract_version: int
    reconciliation_identity_contract_version: int
    attestation_contract_version: int
    _construction_token: object

    def __post_init__(self) -> None:
        if self._construction_token is not _CONSTRUCTION_TOKEN:
            raise TypeError(
                "ReconciledRegistry requires reconciliation construction"
            )


def _create_reconciled_registry(
    *,
    registry: RegistryDispositionRegistry,
    authority: object,
    report: object,
) -> ReconciledRegistry:
    if getattr(report, "reconciled", False) is not True:
        raise ValueError("reconciliation must be successful")
    if getattr(report, "discrepancies", None) != ():
        raise ValueError("successful reconciliation requires no discrepancies")
    aggregate = compute_registry_aggregate_identity(registry)
    inventory = compute_authority_inventory_identity(authority)
    attested = compute_attested_reconciliation_identity(
        registry_aggregate_identity=aggregate,
        authority_inventory_identity=inventory,
        phase_3_report_identity=report.reconciliation_identity,
        report_summary=_summary(report),
    )
    identity = compute_reconciled_registry_identity(
        registry_aggregate_identity=aggregate,
        authority_inventory_identity=inventory,
        attested_reconciliation_identity=attested,
    )
    value = ReconciledRegistry(
        registry=registry,
        reconciliation_report=report,
        registry_aggregate_identity=aggregate,
        authority_inventory_identity=inventory,
        phase_3_report_identity=report.reconciliation_identity,
        attested_reconciliation_identity=attested,
        reconciled_registry_identity=identity,
        registry_aggregate_contract_version=(
            REGISTRY_AGGREGATE_IDENTITY_CONTRACT_VERSION
        ),
        authority_inventory_contract_version=(
            AUTHORITY_INVENTORY_IDENTITY_CONTRACT_VERSION
        ),
        reconciliation_identity_contract_version=(
            RECONCILIATION_IDENTITY_CONTRACT_VERSION
        ),
        attestation_contract_version=(
            RECONCILED_REGISTRY_ATTESTATION_CONTRACT_VERSION
        ),
        _construction_token=_CONSTRUCTION_TOKEN,
    )
    return verify_reconciled_registry(value)


def verify_reconciled_registry(
    value: ReconciledRegistry,
) -> ReconciledRegistry:
    if not isinstance(value, ReconciledRegistry):
        raise ValueError("invalid reconciled registry")
    expected_versions = (
        REGISTRY_AGGREGATE_IDENTITY_CONTRACT_VERSION,
        AUTHORITY_INVENTORY_IDENTITY_CONTRACT_VERSION,
        RECONCILIATION_IDENTITY_CONTRACT_VERSION,
        RECONCILED_REGISTRY_ATTESTATION_CONTRACT_VERSION,
    )
    observed_versions = (
        value.registry_aggregate_contract_version,
        value.authority_inventory_contract_version,
        value.reconciliation_identity_contract_version,
        value.attestation_contract_version,
    )
    if observed_versions != expected_versions:
        raise ValueError("unsupported attestation contract version")
    report = value.reconciliation_report
    if (
        getattr(report, "reconciled", False) is not True
        or getattr(report, "discrepancies", None) != ()
    ):
        raise ValueError("reconciliation report is not successful")
    aggregate = compute_registry_aggregate_identity(value.registry)
    if aggregate != value.registry_aggregate_identity:
        raise ValueError("registry aggregate identity mismatch")
    if report.reconciliation_identity != value.phase_3_report_identity:
        raise ValueError("Phase 3 report identity mismatch")
    attested = compute_attested_reconciliation_identity(
        registry_aggregate_identity=aggregate,
        authority_inventory_identity=value.authority_inventory_identity,
        phase_3_report_identity=value.phase_3_report_identity,
        report_summary=_summary(report),
    )
    if attested != value.attested_reconciliation_identity:
        raise ValueError("attested reconciliation identity mismatch")
    identity = compute_reconciled_registry_identity(
        registry_aggregate_identity=aggregate,
        authority_inventory_identity=value.authority_inventory_identity,
        attested_reconciliation_identity=attested,
    )
    if identity != value.reconciled_registry_identity:
        raise ValueError("reconciled registry identity mismatch")
    return value
