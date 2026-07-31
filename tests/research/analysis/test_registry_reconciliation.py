from __future__ import annotations

from dataclasses import replace

import pytest

from src.research.analysis.registry_disposition_builder import (
    RegistryDispositionRegistry,
)
from src.research.analysis.registry_disposition_domain import (
    AuthorityQualifiedEvidenceReference,
    CandidateRelationship,
    DispositionRecord,
    RegistryDisposition,
    RegistryRelationshipRecordIdentity,
    RelationshipCompletenessPolicy,
    RelationshipEvidenceBinding,
    RelationshipType,
)
from src.research.analysis.registry_reconciliation import (
    ExpectedRegistryRelationship,
    RegistryReconciliationAuthority,
    RegistryReconciler,
)
from src.research.provenance.canonical import compute_research_run_id


SUBJECT = "atr_regime=high__session=London"


def _sha(value: str) -> str:
    return "sha256:" + value * 64


def _reference(key: str) -> AuthorityQualifiedEvidenceReference:
    payload = {
        "evidence_authority_identity": _sha("a"),
        "evidence_object_key": [key],
        "evidence_object_type": "lineage_row",
    }
    return AuthorityQualifiedEvidenceReference(
        evidence_authority_identity=_sha("a"),
        evidence_object_type="lineage_row",
        evidence_object_key=(key,),
        evidence_reference_identity=compute_research_run_id(payload),
    )


def _relationship(
    relationship_type: RelationshipType,
    *,
    references: tuple[AuthorityQualifiedEvidenceReference, ...] | None = None,
) -> CandidateRelationship:
    selected = tuple(
        sorted(
            references or (_reference("LINEAGE_1"),),
            key=lambda item: item.evidence_reference_identity,
        )
    )
    binding_identity = compute_research_run_id(
        {
            "evidence_authority_identity": _sha("a"),
            "evidence_reference_identities": [
                item.evidence_reference_identity for item in selected
            ],
        }
    )
    binding = RelationshipEvidenceBinding(
        evidence_authority_identity=_sha("a"),
        evidence_references=selected,
        evidence_binding_identity=binding_identity,
    )
    object_identity = (
        "session=London"
        if relationship_type is RelationshipType.PATTERN_MEMBERSHIP
        else "cluster-1"
    )
    key = (
        relationship_type.value,
        SUBJECT,
        object_identity,
        _sha("a"),
    )
    semantic_identity = compute_research_run_id(
        {
            "relationship_type": relationship_type.value,
            "semantic_key": list(key),
        }
    )
    record_identity = compute_research_run_id(
        {
            "completeness_policy": "MANDATORY_COMPLETE",
            "evidence_binding_identity": binding_identity,
            "relationship_authority_identity": _sha("a"),
            "semantic_relationship_identity": semantic_identity,
        }
    )
    record = RegistryRelationshipRecordIdentity(
        registry_relationship_record_identity=record_identity,
        semantic_relationship_identity=semantic_identity,
        relationship_authority_identity=_sha("a"),
        completeness_policy=(
            RelationshipCompletenessPolicy.MANDATORY_COMPLETE
        ),
        evidence_binding_identity=binding_identity,
    )
    return CandidateRelationship(
        record_identity=record,
        semantic_relationship_identity=semantic_identity,
        semantic_key=key,
        relationship_type=relationship_type,
        subject_candidate_identity=SUBJECT,
        object_identity=object_identity,
        relationship_authority_identity=_sha("a"),
        completeness_policy=(
            RelationshipCompletenessPolicy.MANDATORY_COMPLETE
        ),
        evidence_binding=binding,
    )


def _registry() -> RegistryDispositionRegistry:
    pattern = _relationship(RelationshipType.PATTERN_MEMBERSHIP)
    cluster = _relationship(RelationshipType.CLUSTER_MEMBERSHIP)
    return RegistryDispositionRegistry(
        authoritative_members=(),
        disposition_records=(
            DispositionRecord(
                candidate_identity=SUBJECT,
                disposition=RegistryDisposition.NON_MEMBER,
                disposition_authority_identity=_sha("b"),
                provenance_identity=_sha("c"),
            ),
        ),
        exact_mask_equivalence_relationships=(),
        equivalence_representative_relationships=(),
        parent_lineage_relationships=(),
        pattern_membership_relationships=(pattern,),
        cluster_membership_relationships=(cluster,),
    )


def _expected(
    relationship: CandidateRelationship,
) -> ExpectedRegistryRelationship:
    return ExpectedRegistryRelationship(
        relationship_type=relationship.relationship_type,
        semantic_key=relationship.semantic_key,
        semantic_relationship_identity=(
            relationship.semantic_relationship_identity
        ),
        relationship_authority_identity=(
            relationship.relationship_authority_identity
        ),
        completeness_policy=relationship.completeness_policy,
        evidence_reference_payloads=tuple(
            (
                item.evidence_reference_identity,
                item.evidence_authority_identity,
                item.evidence_object_type,
                item.evidence_object_key,
            )
            for item in relationship.evidence_binding.evidence_references
        ),
        evidence_binding_identity=(
            relationship.evidence_binding.evidence_binding_identity
        ),
        registry_relationship_record_identity=(
            relationship.record_identity
            .registry_relationship_record_identity
        ),
    )


def _authority(
    registry: RegistryDispositionRegistry,
) -> RegistryReconciliationAuthority:
    relationships = (
        *registry.pattern_membership_relationships,
        *registry.cluster_membership_relationships,
    )
    return RegistryReconciliationAuthority(
        validated_candidate_identities=(),
        evaluated_nonvalidated_candidate_identities=(SUBJECT,),
        expected_relationships=tuple(
            sorted(_expected(item) for item in relationships)
        ),
    )


def test_reconciles_shared_binding_and_is_deterministic() -> None:
    registry = _registry()
    authority = _authority(registry)

    first = RegistryReconciler().reconcile(
        registry=registry, authority=authority
    )
    second = RegistryReconciler().reconcile(
        registry=replace(
            registry,
            pattern_membership_relationships=tuple(
                reversed(registry.pattern_membership_relationships)
            ),
        ),
        authority=authority,
    )

    assert first == second
    assert first.reconciled is True
    assert first.relationship_count == 2
    assert first.unique_evidence_binding_count == 1


@pytest.mark.parametrize(
    "mutation",
    (
        "population",
        "missing_disposition",
        "unexpected_disposition",
        "duplicate_disposition",
        "missing_relationship",
        "unexpected_relationship",
        "duplicate_relationship",
        "broken_semantic",
        "broken_binding",
        "broken_record",
        "mixed_authority",
        "unexpected_completeness",
        "duplicate_witness",
        "unexpected_witness",
    ),
)
def test_reconciliation_fails_closed(mutation: str) -> None:
    registry = _registry()
    authority = _authority(registry)
    pattern = registry.pattern_membership_relationships[0]

    if mutation == "population":
        authority = replace(
            authority,
            evaluated_nonvalidated_candidate_identities=(),
        )
    elif mutation == "missing_disposition":
        registry = replace(registry, disposition_records=())
    elif mutation == "unexpected_disposition":
        registry = replace(
            registry,
            disposition_records=registry.disposition_records
            + (
                replace(
                    registry.disposition_records[0],
                    candidate_identity="atr_regime=low",
                ),
            ),
        )
    elif mutation == "duplicate_disposition":
        registry = replace(
            registry,
            disposition_records=registry.disposition_records * 2,
        )
    elif mutation == "missing_relationship":
        registry = replace(
            registry, pattern_membership_relationships=()
        )
    elif mutation == "unexpected_relationship":
        authority = replace(
            authority,
            expected_relationships=authority.expected_relationships[:-1],
        )
    elif mutation == "duplicate_relationship":
        registry = replace(
            registry,
            pattern_membership_relationships=(pattern, pattern),
        )
    elif mutation == "broken_semantic":
        object.__setattr__(
            pattern, "semantic_relationship_identity", _sha("f")
        )
    elif mutation == "broken_binding":
        object.__setattr__(
            pattern.evidence_binding,
            "evidence_binding_identity",
            _sha("f"),
        )
    elif mutation == "broken_record":
        object.__setattr__(
            pattern.record_identity,
            "registry_relationship_record_identity",
            _sha("f"),
        )
    elif mutation == "mixed_authority":
        object.__setattr__(
            pattern, "relationship_authority_identity", _sha("f")
        )
    elif mutation == "unexpected_completeness":
        object.__setattr__(
            pattern,
            "completeness_policy",
            RelationshipCompletenessPolicy.EXCLUDED,
        )
    elif mutation == "duplicate_witness":
        reference = pattern.evidence_binding.evidence_references[0]
        object.__setattr__(
            pattern.evidence_binding,
            "evidence_references",
            (reference, reference),
        )
    elif mutation == "unexpected_witness":
        object.__setattr__(
            pattern.evidence_binding,
            "evidence_references",
            (
                *pattern.evidence_binding.evidence_references,
                _reference("LINEAGE_2"),
            ),
        )

    with pytest.raises(ValueError):
        RegistryReconciler().reconcile(
            registry=registry, authority=authority
        )


def test_rejects_conflicting_reuse_of_binding_identity() -> None:
    registry = _registry()
    cluster = registry.cluster_membership_relationships[0]
    object.__setattr__(
        cluster.evidence_binding,
        "evidence_references",
        (_reference("LINEAGE_2"),),
    )

    with pytest.raises(ValueError):
        RegistryReconciler().reconcile(
            registry=registry,
            authority=_authority(_registry()),
        )
