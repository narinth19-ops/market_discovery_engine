from __future__ import annotations

from dataclasses import dataclass, replace

from src.research.analysis.registry_disposition_builder import (
    RegistryDispositionRegistry,
)
from src.research.analysis.registry_disposition_domain import (
    CandidateRelationship,
    RegistryDisposition,
    RelationshipCompletenessPolicy,
    RelationshipType,
)
from src.research.provenance.canonical import compute_research_run_id


EvidenceReferencePayload = tuple[
    str, str, str, tuple[str, ...]
]


@dataclass(frozen=True, order=True)
class ExpectedRegistryRelationship:
    relationship_type: RelationshipType
    semantic_key: tuple[str, ...]
    semantic_relationship_identity: str
    relationship_authority_identity: str
    completeness_policy: RelationshipCompletenessPolicy
    evidence_reference_payloads: tuple[
        EvidenceReferencePayload, ...
    ]
    evidence_binding_identity: str
    registry_relationship_record_identity: str


@dataclass(frozen=True)
class RegistryReconciliationAuthority:
    validated_candidate_identities: tuple[str, ...]
    evaluated_nonvalidated_candidate_identities: tuple[str, ...]
    expected_relationships: tuple[
        ExpectedRegistryRelationship, ...
    ]

    def __post_init__(self) -> None:
        for values, name in (
            (
                self.validated_candidate_identities,
                "validated candidate identities",
            ),
            (
                self.evaluated_nonvalidated_candidate_identities,
                "evaluated nonvalidated candidate identities",
            ),
            (
                self.expected_relationships,
                "expected relationships",
            ),
        ):
            if tuple(sorted(values)) != values or len(set(values)) != len(
                values
            ):
                raise ValueError(f"{name} must be unique and ordered")
        if set(self.validated_candidate_identities).intersection(
            self.evaluated_nonvalidated_candidate_identities
        ):
            raise ValueError(
                "validated and evaluated populations must be disjoint"
            )


@dataclass(frozen=True, order=True)
class RegistryReconciliationReport:
    reconciliation_identity: str
    validated_candidate_count: int
    evaluated_nonvalidated_candidate_count: int
    disposition_count: int
    relationship_count: int
    evidence_reference_count: int
    unique_evidence_binding_count: int
    unique_registry_record_count: int
    mandatory_complete_relationship_count: int
    discrepancies: tuple[str, ...]
    reconciled: bool


class RegistryReconciler:
    def reconcile_successfully(
        self,
        *,
        registry: RegistryDispositionRegistry,
        authority: RegistryReconciliationAuthority,
    ):
        from src.research.analysis.reconciled_registry_attestation import (
            _create_reconciled_registry,
        )

        report = self.reconcile(
            registry=registry,
            authority=authority,
        )
        return _create_reconciled_registry(
            registry=registry,
            authority=authority,
            report=report,
        )

    def reconcile(
        self,
        *,
        registry: RegistryDispositionRegistry,
        authority: RegistryReconciliationAuthority,
    ) -> RegistryReconciliationReport:
        if not isinstance(registry, RegistryDispositionRegistry):
            raise ValueError("registry has invalid type")
        if not isinstance(authority, RegistryReconciliationAuthority):
            raise ValueError("reconciliation authority has invalid type")

        validated = set(authority.validated_candidate_identities)
        evaluated = set(
            authority.evaluated_nonvalidated_candidate_identities
        )
        member_candidates = [
            member.candidate_identity
            for member in registry.authoritative_members
        ]
        if len(set(member_candidates)) != len(member_candidates):
            raise ValueError("duplicate authoritative member")
        if set(member_candidates) != validated:
            raise ValueError("authoritative member population mismatch")
        for member in registry.authoritative_members:
            replace(member.record_identity)
            replace(member)

        disposition_candidates = [
            record.candidate_identity
            for record in registry.disposition_records
        ]
        if len(set(disposition_candidates)) != len(
            disposition_candidates
        ):
            raise ValueError("duplicate disposition")
        if set(disposition_candidates) != validated | evaluated:
            raise ValueError("disposition population mismatch")
        for record in registry.disposition_records:
            replace(record)
            expected = (
                RegistryDisposition.AUTHORITATIVE_VALIDATED_MEMBER
                if record.candidate_identity in validated
                else RegistryDisposition.NON_MEMBER
            )
            if record.disposition is not expected:
                raise ValueError("unexpected disposition")

        relationships = self._relationships(registry)
        semantic_ids: set[str] = set()
        record_ids: set[str] = set()
        binding_payloads: dict[
            str, tuple[str, tuple[str, ...]]
        ] = {}
        observed: list[ExpectedRegistryRelationship] = []

        for relationship in relationships:
            self._validate_relationship(relationship)
            if relationship.semantic_relationship_identity in semantic_ids:
                raise ValueError("duplicate semantic relationship")
            semantic_ids.add(relationship.semantic_relationship_identity)
            record_id = (
                relationship.record_identity
                .registry_relationship_record_identity
            )
            if record_id in record_ids:
                raise ValueError("duplicate registry relationship record")
            record_ids.add(record_id)

            references = relationship.evidence_binding.evidence_references
            payload = (
                relationship.evidence_binding.evidence_authority_identity,
                tuple(
                    reference.evidence_reference_identity
                    for reference in references
                ),
            )
            binding_id = (
                relationship.evidence_binding.evidence_binding_identity
            )
            previous = binding_payloads.setdefault(binding_id, payload)
            if previous != payload:
                raise ValueError(
                    "conflicting evidence-binding payload"
                )
            observed.append(self._expected(relationship))

        ordered_observed = tuple(sorted(observed))
        if ordered_observed != authority.expected_relationships:
            raise ValueError("relationship or evidence inventory mismatch")

        identity = compute_research_run_id(
            {
                "validated_candidate_identities": sorted(validated),
                "evaluated_nonvalidated_candidate_identities": sorted(
                    evaluated
                ),
                "disposition_candidates": sorted(
                    disposition_candidates
                ),
                "semantic_relationship_identities": sorted(
                    semantic_ids
                ),
                "registry_relationship_record_identities": sorted(
                    record_ids
                ),
                "evidence_binding_identities": sorted(binding_payloads),
            }
        )
        return RegistryReconciliationReport(
            reconciliation_identity=identity,
            validated_candidate_count=len(validated),
            evaluated_nonvalidated_candidate_count=len(evaluated),
            disposition_count=len(registry.disposition_records),
            relationship_count=len(relationships),
            evidence_reference_count=sum(
                len(item.evidence_binding.evidence_references)
                for item in relationships
            ),
            unique_evidence_binding_count=len(binding_payloads),
            unique_registry_record_count=len(record_ids),
            mandatory_complete_relationship_count=len(relationships),
            discrepancies=(),
            reconciled=True,
        )

    def _relationships(
        self, registry: RegistryDispositionRegistry
    ) -> tuple[CandidateRelationship, ...]:
        return tuple(
            relationship
            for collection in (
                registry.exact_mask_equivalence_relationships,
                registry.equivalence_representative_relationships,
                registry.parent_lineage_relationships,
                registry.pattern_membership_relationships,
                registry.cluster_membership_relationships,
            )
            for relationship in collection
        )

    def _validate_relationship(
        self, relationship: CandidateRelationship
    ) -> None:
        if not isinstance(relationship, CandidateRelationship):
            raise ValueError("relationship has invalid type")
        for reference in relationship.evidence_binding.evidence_references:
            replace(reference)
        replace(relationship.evidence_binding)
        replace(relationship.record_identity)
        replace(relationship)
        if (
            relationship.completeness_policy
            is not RelationshipCompletenessPolicy.MANDATORY_COMPLETE
        ):
            raise ValueError("unexpected completeness policy")
        if (
            relationship.relationship_authority_identity
            != relationship.evidence_binding.evidence_authority_identity
        ):
            raise ValueError("relationship authority mismatch")

    def _expected(
        self, relationship: CandidateRelationship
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
                    reference.evidence_reference_identity,
                    reference.evidence_authority_identity,
                    reference.evidence_object_type,
                    reference.evidence_object_key,
                )
                for reference in (
                    relationship.evidence_binding.evidence_references
                )
            ),
            evidence_binding_identity=(
                relationship.evidence_binding.evidence_binding_identity
            ),
            registry_relationship_record_identity=(
                relationship.record_identity
                .registry_relationship_record_identity
            ),
        )
