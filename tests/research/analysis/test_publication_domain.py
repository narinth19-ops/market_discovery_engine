from __future__ import annotations

from dataclasses import FrozenInstanceError, replace

import pytest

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
from src.research.analysis.registry_disposition_domain import (
    RegistryDisposition,
    RelationshipCompletenessPolicy,
    RelationshipType,
)


def _sha(character: str) -> str:
    return f"sha256:{character * 64}"


def _member() -> PublishedRegistryMember:
    return PublishedRegistryMember(
        registry_member_record_identity=_sha("1"),
        candidate_identity="session=London",
        validation_authority_identity=_sha("2"),
        validation_record_identity=_sha("3"),
        membership_disposition=(
            RegistryDisposition.AUTHORITATIVE_VALIDATED_MEMBER
        ),
        provenance_identity=_sha("4"),
    )


def _disposition() -> PublishedDisposition:
    return PublishedDisposition(
        published_disposition_identity=_sha("5"),
        candidate_identity="session=London",
        disposition=RegistryDisposition.AUTHORITATIVE_VALIDATED_MEMBER,
        disposition_authority_identity=_sha("6"),
        provenance_identity=_sha("4"),
        identity_contract_version=1,
    )


def _reference() -> PublishedEvidenceReference:
    return PublishedEvidenceReference(
        evidence_reference_identity=_sha("7"),
        evidence_authority_identity=_sha("8"),
        evidence_object_type="exact_zero_edge",
        evidence_object_key=("session=London", "session=NewYork"),
    )


def _binding() -> PublishedEvidenceBinding:
    return PublishedEvidenceBinding(
        evidence_binding_identity=_sha("9"),
        evidence_authority_identity=_sha("8"),
        witness_count=1,
    )


def _binding_member() -> PublishedEvidenceBindingMember:
    return PublishedEvidenceBindingMember(
        binding_member_identity=_sha("a"),
        evidence_binding_identity=_sha("9"),
        evidence_reference_identity=_sha("7"),
        witness_ordinal=0,
        identity_contract_version=1,
    )


def _relationship() -> PublishedRelationship:
    return PublishedRelationship(
        registry_relationship_record_identity=_sha("b"),
        semantic_relationship_identity=_sha("c"),
        relationship_type=RelationshipType.EXACT_MASK_EQUIVALENCE,
        semantic_key=(
            RelationshipType.EXACT_MASK_EQUIVALENCE.value,
            "session=London",
            "session=NewYork",
            _sha("d"),
        ),
        subject_candidate_identity="session=London",
        object_identity="session=NewYork",
        relationship_authority_identity=_sha("8"),
        completeness_policy=(
            RelationshipCompletenessPolicy.MANDATORY_COMPLETE
        ),
        evidence_binding_identity=_sha("9"),
    )


def _summary() -> PublicationSummary:
    return PublicationSummary(
        publication_summary_identity=_sha("e"),
        source_reconciled_registry_identity=_sha("f"),
        member_count=1,
        disposition_count=1,
        relationship_count=1,
        evidence_reference_count=1,
        evidence_binding_count=1,
        evidence_binding_member_count=1,
        identity_contract_version=1,
    )


def _provenance() -> PublicationProvenanceReference:
    return PublicationProvenanceReference(
        publication_provenance_identity=_sha("0"),
        source_reconciled_registry_identity=_sha("f"),
        registry_aggregate_identity=_sha("1"),
        authority_inventory_identity=_sha("2"),
        attested_reconciliation_identity=_sha("3"),
        publication_schema_version=1,
        identity_contract_version=1,
    )


def _aggregate(**changes: object) -> PublicationAggregate:
    values: dict[str, object] = {
        "publication_aggregate_identity": _sha("4"),
        "source_reconciled_registry_identity": _sha("f"),
        "publication_schema_version": 1,
        "identity_contract_version": 1,
        "members": (_member(),),
        "dispositions": (_disposition(),),
        "relationships": (_relationship(),),
        "evidence_references": (_reference(),),
        "evidence_bindings": (_binding(),),
        "evidence_binding_members": (_binding_member(),),
        "summary": _summary(),
        "provenance": _provenance(),
    }
    values.update(changes)
    return PublicationAggregate(**values)


@pytest.mark.parametrize(
    "factory",
    (
        _member,
        _disposition,
        _reference,
        _binding,
        _binding_member,
        _relationship,
        _summary,
        _provenance,
        _aggregate,
    ),
)
def test_publication_objects_are_immutable(factory) -> None:
    value = factory()
    with pytest.raises(FrozenInstanceError):
        value.identity_contract_version = 2  # type: ignore[attr-defined]


def test_required_fields_and_supplied_identities_are_validated() -> None:
    with pytest.raises(ValueError, match="candidate_identity"):
        replace(_member(), candidate_identity="")
    with pytest.raises(ValueError, match="sha256"):
        replace(_disposition(), published_disposition_identity="bad")
    with pytest.raises(ValueError, match="version"):
        replace(_summary(), identity_contract_version=0)
    with pytest.raises(ValueError, match="enum"):
        replace(_relationship(), relationship_type="bad")  # type: ignore[arg-type]


def test_binding_and_member_validate_counts_and_ordinals() -> None:
    with pytest.raises(ValueError, match="witness_count"):
        replace(_binding(), witness_count=0)
    with pytest.raises(ValueError, match="witness_ordinal"):
        replace(_binding_member(), witness_ordinal=-1)


def test_aggregate_validates_all_foreign_keys() -> None:
    with pytest.raises(ValueError, match="relationship.*binding"):
        _aggregate(
            relationships=(
                replace(
                    _relationship(),
                    evidence_binding_identity=_sha("a"),
                ),
            )
        )
    with pytest.raises(ValueError, match="binding member.*reference"):
        _aggregate(
            evidence_binding_members=(
                replace(
                    _binding_member(),
                    evidence_reference_identity=_sha("a"),
                ),
            )
        )
    with pytest.raises(ValueError, match="subject"):
        _aggregate(
            relationships=(
                replace(
                    _relationship(),
                    subject_candidate_identity="weekday=Monday",
                ),
            )
        )


@pytest.mark.parametrize(
    ("field", "duplicate"),
    (
        ("members", _member()),
        ("dispositions", _disposition()),
        ("relationships", _relationship()),
        ("evidence_references", _reference()),
        ("evidence_bindings", _binding()),
        ("evidence_binding_members", _binding_member()),
    ),
)
def test_aggregate_rejects_duplicate_identities(
    field: str, duplicate: object
) -> None:
    with pytest.raises(ValueError, match="duplicate"):
        _aggregate(**{field: (duplicate, duplicate)})


def test_aggregate_rejects_orphan_binding_and_reference() -> None:
    with pytest.raises(ValueError, match="orphan evidence binding"):
        _aggregate(
            evidence_bindings=(
                _binding(),
                replace(
                    _binding(),
                    evidence_binding_identity=_sha("a"),
                ),
            )
        )
    with pytest.raises(ValueError, match="orphan evidence reference"):
        _aggregate(
            evidence_references=(
                _reference(),
                replace(
                    _reference(),
                    evidence_reference_identity=_sha("a"),
                ),
            )
        )


def test_aggregate_requires_contiguous_witness_ordinals() -> None:
    with pytest.raises(ValueError, match="contiguous"):
        _aggregate(
            evidence_binding_members=(
                replace(_binding_member(), witness_ordinal=1),
            )
        )


def test_aggregate_requires_exact_witness_count() -> None:
    with pytest.raises(ValueError, match="witness count"):
        _aggregate(
            evidence_bindings=(
                replace(_binding(), witness_count=2),
            )
        )


def test_aggregate_requires_canonical_collection_order() -> None:
    first = _member()
    second = replace(
        first,
        registry_member_record_identity=_sha("0"),
        candidate_identity="breakout_strength_bucket=high",
    )
    with pytest.raises(ValueError, match="canonical order"):
        _aggregate(
            members=(first, second),
            dispositions=(
                _disposition(),
                replace(
                    _disposition(),
                    published_disposition_identity=_sha("0"),
                    candidate_identity=second.candidate_identity,
                ),
            ),
            summary=replace(
                _summary(),
                member_count=2,
                disposition_count=2,
            ),
        )


def test_aggregate_validates_summary_counts() -> None:
    with pytest.raises(ValueError, match="summary"):
        _aggregate(
            summary=replace(_summary(), relationship_count=2)
        )


def test_aggregate_validates_provenance_and_source_identity() -> None:
    with pytest.raises(ValueError, match="summary source"):
        _aggregate(
            summary=replace(
                _summary(),
                source_reconciled_registry_identity=_sha("a"),
            )
        )
    with pytest.raises(ValueError, match="provenance source"):
        _aggregate(
            provenance=replace(
                _provenance(),
                source_reconciled_registry_identity=_sha("a"),
            )
        )
    with pytest.raises(ValueError, match="schema version"):
        _aggregate(
            provenance=replace(
                _provenance(),
                publication_schema_version=2,
            )
        )


def test_valid_publication_aggregate_is_deterministic_value() -> None:
    assert _aggregate() == _aggregate()
