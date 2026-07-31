from __future__ import annotations

from src.research.analysis.publication_domain import PublicationAggregate
from src.research.analysis.registry_disposition_domain import (
    RegistryDisposition,
)
from src.research.provenance.canonical import compute_research_run_id


PUBLICATION_SCHEMA_VERSION = 1
PUBLICATION_DISPOSITION_IDENTITY_CONTRACT_VERSION = 1
BINDING_MEMBER_IDENTITY_CONTRACT_VERSION = 1
PUBLICATION_SUMMARY_IDENTITY_CONTRACT_VERSION = 1
PUBLICATION_PROVENANCE_IDENTITY_CONTRACT_VERSION = 1
PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION = 1


def compute_publication_disposition_identity(
    *,
    candidate_identity: str,
    disposition: RegistryDisposition,
    disposition_authority_identity: str,
    provenance_identity: str,
    identity_contract_version: int = (
        PUBLICATION_DISPOSITION_IDENTITY_CONTRACT_VERSION
    ),
) -> str:
    return compute_research_run_id(
        {
            "identity_contract_version": identity_contract_version,
            "candidate_identity": candidate_identity,
            "disposition": disposition.value,
            "disposition_authority_identity": (
                disposition_authority_identity
            ),
            "provenance_identity": provenance_identity,
        }
    )


def compute_binding_member_identity(
    *,
    evidence_binding_identity: str,
    evidence_reference_identity: str,
    witness_ordinal: int,
    identity_contract_version: int = (
        BINDING_MEMBER_IDENTITY_CONTRACT_VERSION
    ),
) -> str:
    return compute_research_run_id(
        {
            "identity_contract_version": identity_contract_version,
            "evidence_binding_identity": evidence_binding_identity,
            "evidence_reference_identity": evidence_reference_identity,
            "witness_ordinal": witness_ordinal,
        }
    )


def compute_publication_summary_identity(
    *,
    source_reconciled_registry_identity: str,
    member_count: int,
    disposition_count: int,
    relationship_count: int,
    evidence_reference_count: int,
    evidence_binding_count: int,
    evidence_binding_member_count: int,
    identity_contract_version: int = (
        PUBLICATION_SUMMARY_IDENTITY_CONTRACT_VERSION
    ),
) -> str:
    return compute_research_run_id(
        {
            "identity_contract_version": identity_contract_version,
            "source_reconciled_registry_identity": (
                source_reconciled_registry_identity
            ),
            "member_count": member_count,
            "disposition_count": disposition_count,
            "relationship_count": relationship_count,
            "evidence_reference_count": evidence_reference_count,
            "evidence_binding_count": evidence_binding_count,
            "evidence_binding_member_count": (
                evidence_binding_member_count
            ),
        }
    )


def compute_publication_provenance_identity(
    *,
    source_reconciled_registry_identity: str,
    registry_aggregate_identity: str,
    authority_inventory_identity: str,
    attested_reconciliation_identity: str,
    publication_schema_version: int,
    identity_contract_version: int = (
        PUBLICATION_PROVENANCE_IDENTITY_CONTRACT_VERSION
    ),
) -> str:
    return compute_research_run_id(
        {
            "identity_contract_version": identity_contract_version,
            "source_reconciled_registry_identity": (
                source_reconciled_registry_identity
            ),
            "registry_aggregate_identity": registry_aggregate_identity,
            "authority_inventory_identity": authority_inventory_identity,
            "attested_reconciliation_identity": (
                attested_reconciliation_identity
            ),
            "publication_schema_version": publication_schema_version,
        }
    )


def compute_publication_aggregate_identity(
    *,
    source_reconciled_registry_identity: str,
    publication_schema_version: int,
    member_identities: tuple[str, ...],
    disposition_identities: tuple[str, ...],
    relationship_identities: tuple[str, ...],
    evidence_reference_identities: tuple[str, ...],
    evidence_binding_identities: tuple[str, ...],
    binding_member_identities: tuple[str, ...],
    summary_identity: str,
    provenance_identity: str,
    identity_contract_version: int = (
        PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION
    ),
) -> str:
    inventories = {
        "member_identities": member_identities,
        "disposition_identities": disposition_identities,
        "relationship_identities": relationship_identities,
        "evidence_reference_identities": evidence_reference_identities,
        "evidence_binding_identities": evidence_binding_identities,
        "binding_member_identities": binding_member_identities,
    }
    normalized: dict[str, list[str]] = {}
    for name, values in inventories.items():
        if len(set(values)) != len(values):
            raise ValueError(f"duplicate {name}")
        normalized[name] = sorted(
            values, key=lambda value: value.encode("utf-8")
        )
    return compute_research_run_id(
        {
            "identity_contract_version": identity_contract_version,
            "publication_schema_version": publication_schema_version,
            "source_reconciled_registry_identity": (
                source_reconciled_registry_identity
            ),
            **normalized,
            "summary_identity": summary_identity,
            "provenance_identity": provenance_identity,
        }
    )


def verify_publication_identities(
    aggregate: PublicationAggregate,
) -> PublicationAggregate:
    if not isinstance(aggregate, PublicationAggregate):
        raise ValueError("invalid PublicationAggregate")
    if aggregate.publication_schema_version != PUBLICATION_SCHEMA_VERSION:
        raise ValueError("unsupported publication schema version")
    expected_versions = (
        PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION,
        PUBLICATION_SUMMARY_IDENTITY_CONTRACT_VERSION,
        PUBLICATION_PROVENANCE_IDENTITY_CONTRACT_VERSION,
    )
    observed_versions = (
        aggregate.identity_contract_version,
        aggregate.summary.identity_contract_version,
        aggregate.provenance.identity_contract_version,
    )
    if observed_versions != expected_versions:
        raise ValueError("unsupported publication identity version")

    for disposition in aggregate.dispositions:
        if (
            disposition.identity_contract_version
            != PUBLICATION_DISPOSITION_IDENTITY_CONTRACT_VERSION
        ):
            raise ValueError("unsupported disposition identity version")
        expected = compute_publication_disposition_identity(
            candidate_identity=disposition.candidate_identity,
            disposition=disposition.disposition,
            disposition_authority_identity=(
                disposition.disposition_authority_identity
            ),
            provenance_identity=disposition.provenance_identity,
            identity_contract_version=(
                disposition.identity_contract_version
            ),
        )
        if expected != disposition.published_disposition_identity:
            raise ValueError("publication disposition identity mismatch")

    for member in aggregate.evidence_binding_members:
        if (
            member.identity_contract_version
            != BINDING_MEMBER_IDENTITY_CONTRACT_VERSION
        ):
            raise ValueError("unsupported binding-member identity version")
        expected = compute_binding_member_identity(
            evidence_binding_identity=member.evidence_binding_identity,
            evidence_reference_identity=member.evidence_reference_identity,
            witness_ordinal=member.witness_ordinal,
            identity_contract_version=member.identity_contract_version,
        )
        if expected != member.binding_member_identity:
            raise ValueError("binding-member identity mismatch")

    summary = aggregate.summary
    expected_summary = compute_publication_summary_identity(
        source_reconciled_registry_identity=(
            summary.source_reconciled_registry_identity
        ),
        member_count=summary.member_count,
        disposition_count=summary.disposition_count,
        relationship_count=summary.relationship_count,
        evidence_reference_count=summary.evidence_reference_count,
        evidence_binding_count=summary.evidence_binding_count,
        evidence_binding_member_count=(
            summary.evidence_binding_member_count
        ),
        identity_contract_version=summary.identity_contract_version,
    )
    if expected_summary != summary.publication_summary_identity:
        raise ValueError("publication summary identity mismatch")

    provenance = aggregate.provenance
    expected_provenance = compute_publication_provenance_identity(
        source_reconciled_registry_identity=(
            provenance.source_reconciled_registry_identity
        ),
        registry_aggregate_identity=provenance.registry_aggregate_identity,
        authority_inventory_identity=provenance.authority_inventory_identity,
        attested_reconciliation_identity=(
            provenance.attested_reconciliation_identity
        ),
        publication_schema_version=provenance.publication_schema_version,
        identity_contract_version=provenance.identity_contract_version,
    )
    if expected_provenance != provenance.publication_provenance_identity:
        raise ValueError("publication provenance identity mismatch")

    expected_aggregate = compute_publication_aggregate_identity(
        source_reconciled_registry_identity=(
            aggregate.source_reconciled_registry_identity
        ),
        publication_schema_version=aggregate.publication_schema_version,
        member_identities=tuple(
            value.registry_member_record_identity
            for value in aggregate.members
        ),
        disposition_identities=tuple(
            value.published_disposition_identity
            for value in aggregate.dispositions
        ),
        relationship_identities=tuple(
            value.registry_relationship_record_identity
            for value in aggregate.relationships
        ),
        evidence_reference_identities=tuple(
            value.evidence_reference_identity
            for value in aggregate.evidence_references
        ),
        evidence_binding_identities=tuple(
            value.evidence_binding_identity
            for value in aggregate.evidence_bindings
        ),
        binding_member_identities=tuple(
            value.binding_member_identity
            for value in aggregate.evidence_binding_members
        ),
        summary_identity=summary.publication_summary_identity,
        provenance_identity=provenance.publication_provenance_identity,
        identity_contract_version=aggregate.identity_contract_version,
    )
    if expected_aggregate != aggregate.publication_aggregate_identity:
        raise ValueError("publication aggregate identity mismatch")
    return aggregate
