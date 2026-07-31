from __future__ import annotations

from src.research.analysis.publication_domain import (
    PublicationAggregate,
    PublicationProvenanceReference,
    PublicationSummary,
    PublishedDisposition,
    PublishedEvidenceBinding,
    PublishedEvidenceBindingMember,
    PublishedEvidenceReference,
    PublishedRegistryMember,
    PublishedRelationship,
)
from src.research.analysis.publication_identity import (
    BINDING_MEMBER_IDENTITY_CONTRACT_VERSION,
    PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION,
    PUBLICATION_DISPOSITION_IDENTITY_CONTRACT_VERSION,
    PUBLICATION_PROVENANCE_IDENTITY_CONTRACT_VERSION,
    PUBLICATION_SCHEMA_VERSION,
    PUBLICATION_SUMMARY_IDENTITY_CONTRACT_VERSION,
    compute_binding_member_identity,
    compute_publication_aggregate_identity,
    compute_publication_disposition_identity,
    compute_publication_provenance_identity,
    compute_publication_summary_identity,
    verify_publication_identities,
)
from src.research.analysis.reconciled_registry_attestation import (
    ReconciledRegistry,
    verify_reconciled_registry,
)


class PublicationBuilder:
    def build(
        self, source: ReconciledRegistry
    ) -> PublicationAggregate:
        if not isinstance(source, ReconciledRegistry):
            raise ValueError("PublicationBuilder requires ReconciledRegistry")
        verify_reconciled_registry(source)
        registry = source.registry

        members = tuple(
            sorted(
                (
                    PublishedRegistryMember(
                        registry_member_record_identity=(
                            value.record_identity
                            .registry_member_record_identity
                        ),
                        candidate_identity=value.candidate_identity,
                        validation_authority_identity=(
                            value.validation_authority_identity
                        ),
                        validation_record_identity=(
                            value.validation_record_identity
                        ),
                        membership_disposition=(
                            value.membership_disposition
                        ),
                        provenance_identity=value.provenance_identity,
                    )
                    for value in registry.authoritative_members
                ),
                key=lambda value: value.registry_member_record_identity,
            )
        )
        dispositions = tuple(
            sorted(
                (
                    PublishedDisposition(
                        published_disposition_identity=(
                            compute_publication_disposition_identity(
                                candidate_identity=value.candidate_identity,
                                disposition=value.disposition,
                                disposition_authority_identity=(
                                    value.disposition_authority_identity
                                ),
                                provenance_identity=(
                                    value.provenance_identity
                                ),
                            )
                        ),
                        candidate_identity=value.candidate_identity,
                        disposition=value.disposition,
                        disposition_authority_identity=(
                            value.disposition_authority_identity
                        ),
                        provenance_identity=value.provenance_identity,
                        identity_contract_version=(
                            PUBLICATION_DISPOSITION_IDENTITY_CONTRACT_VERSION
                        ),
                    )
                    for value in registry.disposition_records
                ),
                key=lambda value: value.published_disposition_identity,
            )
        )

        source_relationships = tuple(
            relationship
            for family in (
                registry.exact_mask_equivalence_relationships,
                registry.equivalence_representative_relationships,
                registry.parent_lineage_relationships,
                registry.pattern_membership_relationships,
                registry.cluster_membership_relationships,
            )
            for relationship in family
        )
        relationships = tuple(
            sorted(
                (
                    PublishedRelationship(
                        registry_relationship_record_identity=(
                            value.record_identity
                            .registry_relationship_record_identity
                        ),
                        semantic_relationship_identity=(
                            value.semantic_relationship_identity
                        ),
                        relationship_type=value.relationship_type,
                        semantic_key=value.semantic_key,
                        subject_candidate_identity=(
                            value.subject_candidate_identity
                        ),
                        object_identity=value.object_identity,
                        relationship_authority_identity=(
                            value.relationship_authority_identity
                        ),
                        completeness_policy=value.completeness_policy,
                        evidence_binding_identity=(
                            value.evidence_binding
                            .evidence_binding_identity
                        ),
                    )
                    for value in source_relationships
                ),
                key=lambda value: (
                    value.registry_relationship_record_identity
                ),
            )
        )

        reference_payloads: dict[
            str, tuple[str, str, tuple[str, ...]]
        ] = {}
        binding_payloads: dict[str, tuple[str, tuple[str, ...]]] = {}
        for relationship in source_relationships:
            binding = relationship.evidence_binding
            reference_ids = tuple(
                reference.evidence_reference_identity
                for reference in binding.evidence_references
            )
            binding_payload = (
                binding.evidence_authority_identity,
                reference_ids,
            )
            previous_binding = binding_payloads.setdefault(
                binding.evidence_binding_identity, binding_payload
            )
            if previous_binding != binding_payload:
                raise ValueError("conflicting evidence binding payload")
            for reference in binding.evidence_references:
                payload = (
                    reference.evidence_authority_identity,
                    reference.evidence_object_type,
                    reference.evidence_object_key,
                )
                previous_reference = reference_payloads.setdefault(
                    reference.evidence_reference_identity, payload
                )
                if previous_reference != payload:
                    raise ValueError(
                        "conflicting evidence reference payload"
                    )

        evidence_references = tuple(
            PublishedEvidenceReference(
                evidence_reference_identity=identity,
                evidence_authority_identity=payload[0],
                evidence_object_type=payload[1],
                evidence_object_key=payload[2],
            )
            for identity, payload in sorted(reference_payloads.items())
        )
        evidence_bindings = tuple(
            PublishedEvidenceBinding(
                evidence_binding_identity=identity,
                evidence_authority_identity=payload[0],
                witness_count=len(payload[1]),
            )
            for identity, payload in sorted(binding_payloads.items())
        )
        binding_members = []
        for binding_identity, (_, reference_ids) in sorted(
            binding_payloads.items()
        ):
            for ordinal, reference_identity in enumerate(reference_ids):
                binding_members.append(
                    PublishedEvidenceBindingMember(
                        binding_member_identity=(
                            compute_binding_member_identity(
                                evidence_binding_identity=binding_identity,
                                evidence_reference_identity=(
                                    reference_identity
                                ),
                                witness_ordinal=ordinal,
                            )
                        ),
                        evidence_binding_identity=binding_identity,
                        evidence_reference_identity=reference_identity,
                        witness_ordinal=ordinal,
                        identity_contract_version=(
                            BINDING_MEMBER_IDENTITY_CONTRACT_VERSION
                        ),
                    )
                )
        evidence_binding_members = tuple(
            sorted(
                binding_members,
                key=lambda value: (
                    value.evidence_binding_identity,
                    value.witness_ordinal,
                    value.binding_member_identity,
                ),
            )
        )

        summary_values = {
            "source_reconciled_registry_identity": (
                source.reconciled_registry_identity
            ),
            "member_count": len(members),
            "disposition_count": len(dispositions),
            "relationship_count": len(relationships),
            "evidence_reference_count": len(evidence_references),
            "evidence_binding_count": len(evidence_bindings),
            "evidence_binding_member_count": len(
                evidence_binding_members
            ),
        }
        summary = PublicationSummary(
            publication_summary_identity=(
                compute_publication_summary_identity(**summary_values)
            ),
            **summary_values,
            identity_contract_version=(
                PUBLICATION_SUMMARY_IDENTITY_CONTRACT_VERSION
            ),
        )
        provenance_values = {
            "source_reconciled_registry_identity": (
                source.reconciled_registry_identity
            ),
            "registry_aggregate_identity": (
                source.registry_aggregate_identity
            ),
            "authority_inventory_identity": (
                source.authority_inventory_identity
            ),
            "attested_reconciliation_identity": (
                source.attested_reconciliation_identity
            ),
            "publication_schema_version": PUBLICATION_SCHEMA_VERSION,
        }
        provenance = PublicationProvenanceReference(
            publication_provenance_identity=(
                compute_publication_provenance_identity(
                    **provenance_values
                )
            ),
            **provenance_values,
            identity_contract_version=(
                PUBLICATION_PROVENANCE_IDENTITY_CONTRACT_VERSION
            ),
        )
        aggregate_values = {
            "source_reconciled_registry_identity": (
                source.reconciled_registry_identity
            ),
            "publication_schema_version": PUBLICATION_SCHEMA_VERSION,
            "member_identities": tuple(
                value.registry_member_record_identity for value in members
            ),
            "disposition_identities": tuple(
                value.published_disposition_identity
                for value in dispositions
            ),
            "relationship_identities": tuple(
                value.registry_relationship_record_identity
                for value in relationships
            ),
            "evidence_reference_identities": tuple(
                value.evidence_reference_identity
                for value in evidence_references
            ),
            "evidence_binding_identities": tuple(
                value.evidence_binding_identity
                for value in evidence_bindings
            ),
            "binding_member_identities": tuple(
                value.binding_member_identity
                for value in evidence_binding_members
            ),
            "summary_identity": summary.publication_summary_identity,
            "provenance_identity": (
                provenance.publication_provenance_identity
            ),
        }
        aggregate = PublicationAggregate(
            publication_aggregate_identity=(
                compute_publication_aggregate_identity(**aggregate_values)
            ),
            source_reconciled_registry_identity=(
                source.reconciled_registry_identity
            ),
            publication_schema_version=PUBLICATION_SCHEMA_VERSION,
            identity_contract_version=(
                PUBLICATION_AGGREGATE_IDENTITY_CONTRACT_VERSION
            ),
            members=members,
            dispositions=dispositions,
            relationships=relationships,
            evidence_references=evidence_references,
            evidence_bindings=evidence_bindings,
            evidence_binding_members=evidence_binding_members,
            summary=summary,
            provenance=provenance,
        )
        return verify_publication_identities(aggregate)
