from __future__ import annotations

from typing import Mapping

from src.research.analysis.registry_disposition_builder import (
    RegistryDispositionRegistry,
)
from src.research.provenance.canonical import compute_research_run_id


REGISTRY_AGGREGATE_IDENTITY_CONTRACT_VERSION = 1
AUTHORITY_INVENTORY_IDENTITY_CONTRACT_VERSION = 1
RECONCILIATION_IDENTITY_CONTRACT_VERSION = 1
RECONCILED_REGISTRY_ATTESTATION_CONTRACT_VERSION = 1


def _unique(values: list[str], name: str) -> list[str]:
    if len(set(values)) != len(values):
        raise ValueError(f"duplicate {name} commitment")
    return sorted(values, key=lambda value: value.encode("utf-8"))


def compute_registry_aggregate_identity(
    registry: RegistryDispositionRegistry,
) -> str:
    members = _unique(
        [
            item.record_identity.registry_member_record_identity
            for item in registry.authoritative_members
        ],
        "member",
    )
    dispositions = [
        {
            "candidate_identity": item.candidate_identity,
            "disposition": item.disposition.value,
            "disposition_authority_identity": (
                item.disposition_authority_identity
            ),
            "provenance_identity": item.provenance_identity,
        }
        for item in registry.disposition_records
    ]
    disposition_keys = [
        "|".join(
            (
                item["candidate_identity"],
                item["disposition"],
                item["disposition_authority_identity"],
                item["provenance_identity"],
            )
        )
        for item in dispositions
    ]
    if len(set(disposition_keys)) != len(disposition_keys):
        raise ValueError("duplicate disposition commitment")
    dispositions.sort(
        key=lambda item: tuple(
            str(value).encode("utf-8") for value in item.values()
        )
    )
    families = {
        "EXACT_MASK_EQUIVALENCE": (
            registry.exact_mask_equivalence_relationships
        ),
        "EQUIVALENCE_REPRESENTATIVE": (
            registry.equivalence_representative_relationships
        ),
        "PARENT_LINEAGE": registry.parent_lineage_relationships,
        "PATTERN_MEMBERSHIP": (
            registry.pattern_membership_relationships
        ),
        "CLUSTER_MEMBERSHIP": (
            registry.cluster_membership_relationships
        ),
    }
    relationship_payload = {
        family: _unique(
            [
                item.record_identity
                .registry_relationship_record_identity
                for item in relationships
            ],
            f"{family} relationship",
        )
        for family, relationships in families.items()
    }
    return compute_research_run_id(
        {
            "registry_aggregate_contract_version": (
                REGISTRY_AGGREGATE_IDENTITY_CONTRACT_VERSION
            ),
            "authoritative_member_record_identities": members,
            "disposition_commitments": dispositions,
            "relationship_families": relationship_payload,
        }
    )


def compute_authority_inventory_identity(authority: object) -> str:
    expected = []
    for item in getattr(authority, "expected_relationships"):
        expected.append(
            {
                "relationship_type": item.relationship_type.value,
                "semantic_key": list(item.semantic_key),
                "semantic_relationship_identity": (
                    item.semantic_relationship_identity
                ),
                "relationship_authority_identity": (
                    item.relationship_authority_identity
                ),
                "completeness_policy": item.completeness_policy.value,
                "evidence_reference_payloads": [
                    [
                        identity,
                        evidence_authority,
                        object_type,
                        list(object_key),
                    ]
                    for (
                        identity,
                        evidence_authority,
                        object_type,
                        object_key,
                    ) in item.evidence_reference_payloads
                ],
                "evidence_binding_identity": (
                    item.evidence_binding_identity
                ),
                "registry_relationship_record_identity": (
                    item.registry_relationship_record_identity
                ),
            }
        )
    expected.sort(
        key=lambda item: (
            item["relationship_type"],
            tuple(item["semantic_key"]),
            item["semantic_relationship_identity"],
        )
    )
    keys = [
        (
            item["relationship_type"],
            tuple(item["semantic_key"]),
            item["semantic_relationship_identity"],
        )
        for item in expected
    ]
    if len(set(keys)) != len(keys):
        raise ValueError("duplicate expected relationship commitment")
    return compute_research_run_id(
        {
            "authority_inventory_contract_version": (
                AUTHORITY_INVENTORY_IDENTITY_CONTRACT_VERSION
            ),
            "validated_candidate_identities": sorted(
                getattr(authority, "validated_candidate_identities")
            ),
            "evaluated_nonvalidated_candidate_identities": sorted(
                getattr(
                    authority,
                    "evaluated_nonvalidated_candidate_identities",
                )
            ),
            "expected_relationships": expected,
        }
    )


def compute_attested_reconciliation_identity(
    *,
    registry_aggregate_identity: str,
    authority_inventory_identity: str,
    phase_3_report_identity: str,
    report_summary: Mapping[str, int],
) -> str:
    return compute_research_run_id(
        {
            "reconciliation_identity_contract_version": (
                RECONCILIATION_IDENTITY_CONTRACT_VERSION
            ),
            "registry_aggregate_identity": registry_aggregate_identity,
            "authority_inventory_identity": authority_inventory_identity,
            "phase_3_report_identity": phase_3_report_identity,
            "reconciled": True,
            "discrepancies": [],
            "summary": dict(report_summary),
        }
    )


def compute_reconciled_registry_identity(
    *,
    registry_aggregate_identity: str,
    authority_inventory_identity: str,
    attested_reconciliation_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "attestation_contract_version": (
                RECONCILED_REGISTRY_ATTESTATION_CONTRACT_VERSION
            ),
            "registry_aggregate_identity": registry_aggregate_identity,
            "authority_inventory_identity": authority_inventory_identity,
            "attested_reconciliation_identity": (
                attested_reconciliation_identity
            ),
        }
    )
