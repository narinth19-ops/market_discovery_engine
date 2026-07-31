from __future__ import annotations

from dataclasses import FrozenInstanceError, asdict, replace
import json

import pytest

from src.research.analysis.registry_disposition_domain import (
    AuthorityQualifiedEvidenceReference,
    AuthoritativeMember,
    CandidateRelationship,
    DispositionRecord,
    RegistryDisposition,
    RegistryMemberRecordIdentity,
    RegistryRelationshipRecordIdentity,
    RelationshipCompletenessPolicy,
    RelationshipEvidenceBinding,
    RelationshipType,
)
from src.research.provenance.canonical import compute_research_run_id


def _sha(character: str) -> str:
    return "sha256:" + character * 64


def _evidence_reference_identity(
    *,
    authority: str,
    object_type: str,
    object_key: tuple[str, ...],
) -> str:
    return compute_research_run_id(
        {
            "evidence_authority_identity": authority,
            "evidence_object_key": list(object_key),
            "evidence_object_type": object_type,
        }
    )


def _reference(
    *,
    authority: str = _sha("a"),
    object_type: str = "candidate_pattern_lineage_row",
    object_key: tuple[str, ...] = ("LINEAGE_000001",),
) -> AuthorityQualifiedEvidenceReference:
    return AuthorityQualifiedEvidenceReference(
        evidence_authority_identity=authority,
        evidence_object_type=object_type,
        evidence_object_key=object_key,
        evidence_reference_identity=_evidence_reference_identity(
            authority=authority,
            object_type=object_type,
            object_key=object_key,
        ),
    )


def _binding_identity(
    *,
    authority: str,
    references: tuple[AuthorityQualifiedEvidenceReference, ...],
) -> str:
    return compute_research_run_id(
        {
            "evidence_authority_identity": authority,
            "evidence_reference_identities": [
                reference.evidence_reference_identity
                for reference in references
            ],
        }
    )


def _binding(
    references: tuple[AuthorityQualifiedEvidenceReference, ...] | None = None,
) -> RelationshipEvidenceBinding:
    selected = references or (_reference(),)
    authority = selected[0].evidence_authority_identity
    return RelationshipEvidenceBinding(
        evidence_authority_identity=authority,
        evidence_references=selected,
        evidence_binding_identity=_binding_identity(
            authority=authority,
            references=selected,
        ),
    )


def _member_record_identity(
    *,
    candidate: str = "atr_regime=high__session=London",
    validation_authority: str = _sha("b"),
    validation_record: str = _sha("c"),
    provenance: str = _sha("d"),
) -> RegistryMemberRecordIdentity:
    identity = compute_research_run_id(
        {
            "candidate_identity": candidate,
            "provenance_identity": provenance,
            "validation_authority_identity": validation_authority,
            "validation_record_identity": validation_record,
        }
    )
    return RegistryMemberRecordIdentity(
        registry_member_record_identity=identity,
        candidate_identity=candidate,
        validation_authority_identity=validation_authority,
        validation_record_identity=validation_record,
        provenance_identity=provenance,
    )


def _authoritative_member() -> AuthoritativeMember:
    record_identity = _member_record_identity()
    return AuthoritativeMember(
        record_identity=record_identity,
        candidate_identity=record_identity.candidate_identity,
        validation_authority_identity=(
            record_identity.validation_authority_identity
        ),
        validation_record_identity=(
            record_identity.validation_record_identity
        ),
        membership_disposition=(
            RegistryDisposition.AUTHORITATIVE_VALIDATED_MEMBER
        ),
        provenance_identity=record_identity.provenance_identity,
    )


def _relationship_record_identity(
    *,
    semantic_identity: str,
    authority: str,
    completeness_policy: RelationshipCompletenessPolicy,
    evidence_binding_identity: str,
) -> RegistryRelationshipRecordIdentity:
    identity = compute_research_run_id(
        {
            "completeness_policy": completeness_policy.value,
            "evidence_binding_identity": evidence_binding_identity,
            "relationship_authority_identity": authority,
            "semantic_relationship_identity": semantic_identity,
        }
    )
    return RegistryRelationshipRecordIdentity(
        registry_relationship_record_identity=identity,
        semantic_relationship_identity=semantic_identity,
        relationship_authority_identity=authority,
        completeness_policy=completeness_policy,
        evidence_binding_identity=evidence_binding_identity,
    )


def _relationship() -> CandidateRelationship:
    binding = _binding()
    semantic_key = (
        RelationshipType.PATTERN_MEMBERSHIP.value,
        "atr_regime=high__session=London",
        "session=London",
        _sha("a"),
    )
    semantic_identity = compute_research_run_id(
        {
            "relationship_type": (
                RelationshipType.PATTERN_MEMBERSHIP.value
            ),
            "semantic_key": list(semantic_key),
        }
    )
    authority = _sha("a")
    policy = RelationshipCompletenessPolicy.MANDATORY_COMPLETE
    return CandidateRelationship(
        record_identity=_relationship_record_identity(
            semantic_identity=semantic_identity,
            authority=authority,
            completeness_policy=policy,
            evidence_binding_identity=(
                binding.evidence_binding_identity
            ),
        ),
        semantic_relationship_identity=semantic_identity,
        semantic_key=semantic_key,
        relationship_type=RelationshipType.PATTERN_MEMBERSHIP,
        subject_candidate_identity=(
            "atr_regime=high__session=London"
        ),
        object_identity="session=London",
        relationship_authority_identity=authority,
        completeness_policy=policy,
        evidence_binding=binding,
    )


def test_registry_disposition_records_are_immutable_value_objects() -> None:
    records = (
        _reference(),
        _binding(),
        _member_record_identity(),
        _authoritative_member(),
        DispositionRecord(
            candidate_identity="atr_regime=high",
            disposition=RegistryDisposition.NON_MEMBER,
            disposition_authority_identity=_sha("e"),
            provenance_identity=_sha("f"),
        ),
        _relationship().record_identity,
        _relationship(),
    )

    assert records == (
        _reference(),
        _binding(),
        _member_record_identity(),
        _authoritative_member(),
        DispositionRecord(
            candidate_identity="atr_regime=high",
            disposition=RegistryDisposition.NON_MEMBER,
            disposition_authority_identity=_sha("e"),
            provenance_identity=_sha("f"),
        ),
        _relationship().record_identity,
        _relationship(),
    )
    with pytest.raises(FrozenInstanceError):
        records[0].evidence_object_type = "changed"  # type: ignore[misc]


def test_all_domain_records_are_json_compatible_without_execution_state(
) -> None:
    serialized = json.dumps(
        [
            asdict(_reference()),
            asdict(_binding()),
            asdict(_member_record_identity()),
            asdict(_authoritative_member()),
            asdict(_relationship().record_identity),
            asdict(_relationship()),
        ],
        allow_nan=False,
        sort_keys=True,
    )

    assert "filesystem" not in serialized
    assert "temporary" not in serialized
    assert "timestamp" not in serialized


@pytest.mark.parametrize(
    ("field_name", "value"),
    (
        ("evidence_authority_identity", ""),
        ("evidence_authority_identity", "invalid"),
        ("evidence_object_type", ""),
        ("evidence_object_key", ()),
        ("evidence_object_key", ("",)),
        ("evidence_reference_identity", "invalid"),
    ),
)
def test_evidence_reference_rejects_invalid_identity_fields(
    field_name: str,
    value: object,
) -> None:
    values = asdict(_reference())
    values[field_name] = value

    with pytest.raises(ValueError):
        AuthorityQualifiedEvidenceReference(**values)


def test_evidence_reference_identity_commits_to_authority_type_and_key(
) -> None:
    with pytest.raises(
        ValueError,
        match="evidence_reference_identity",
    ):
        replace(
            _reference(),
            evidence_object_key=("LINEAGE_000002",),
        )


def test_evidence_binding_requires_a_nonempty_collection() -> None:
    with pytest.raises(ValueError, match="must not be empty"):
        RelationshipEvidenceBinding(
            evidence_authority_identity=_sha("a"),
            evidence_references=(),
            evidence_binding_identity=_sha("b"),
        )


def test_evidence_binding_rejects_duplicate_references() -> None:
    reference = _reference()

    with pytest.raises(ValueError, match="duplicate"):
        RelationshipEvidenceBinding(
            evidence_authority_identity=_sha("a"),
            evidence_references=(reference, reference),
            evidence_binding_identity=_sha("b"),
        )


def test_evidence_binding_requires_canonical_reference_order() -> None:
    first, second = sorted(
        (
            _reference(object_key=("LINEAGE_000001",)),
            _reference(object_key=("LINEAGE_000002",)),
        ),
        key=lambda item: item.evidence_reference_identity.encode("utf-8"),
    )

    with pytest.raises(ValueError, match="canonical order"):
        _binding((second, first))


def test_evidence_binding_rejects_mixed_authorities() -> None:
    first = _reference(authority=_sha("a"))
    second = _reference(
        authority=_sha("b"),
        object_key=("LINEAGE_000002",),
    )
    references = tuple(
        sorted(
            (first, second),
            key=lambda item: item.evidence_reference_identity.encode(
                "utf-8"
            ),
        )
    )

    with pytest.raises(ValueError, match="authority"):
        _binding(references)


def test_evidence_binding_identity_commits_to_complete_collection(
) -> None:
    first, second = sorted(
        (
            _reference(object_key=("LINEAGE_000001",)),
            _reference(object_key=("LINEAGE_000002",)),
        ),
        key=lambda item: item.evidence_reference_identity.encode("utf-8"),
    )
    binding = _binding((first, second))

    with pytest.raises(ValueError, match="evidence_binding_identity"):
        replace(binding, evidence_references=(first,))


def test_authoritative_member_requires_authoritative_disposition() -> None:
    with pytest.raises(ValueError, match="authoritative disposition"):
        replace(
            _authoritative_member(),
            membership_disposition=RegistryDisposition.NON_MEMBER,
        )


def test_authoritative_member_identity_matches_validation_and_candidate(
) -> None:
    with pytest.raises(ValueError, match="record identity"):
        replace(
            _authoritative_member(),
            candidate_identity="atr_regime=high__session=Asia",
        )


@pytest.mark.parametrize(
    "disposition",
    tuple(RegistryDisposition),
)
def test_disposition_record_accepts_exactly_the_frozen_membership_states(
    disposition: RegistryDisposition,
) -> None:
    record = DispositionRecord(
        candidate_identity="atr_regime=high",
        disposition=disposition,
        disposition_authority_identity=_sha("e"),
        provenance_identity=_sha("f"),
    )

    assert record.disposition is disposition


def test_disposition_record_rejects_unrecognized_state() -> None:
    with pytest.raises(ValueError, match="disposition"):
        DispositionRecord(
            candidate_identity="atr_regime=high",
            disposition="equivalent",  # type: ignore[arg-type]
            disposition_authority_identity=_sha("e"),
            provenance_identity=_sha("f"),
        )


def test_relationship_accepts_each_frozen_type() -> None:
    for relationship_type in RelationshipType:
        semantic_key = (
            relationship_type.value,
            "subject",
            "object",
        )
        semantic_identity = compute_research_run_id(
            {
                "relationship_type": relationship_type.value,
                "semantic_key": list(semantic_key),
            }
        )
        relationship = replace(
            _relationship(),
            record_identity=_relationship_record_identity(
                semantic_identity=semantic_identity,
                authority=_sha("a"),
                completeness_policy=(
                    RelationshipCompletenessPolicy.MANDATORY_COMPLETE
                ),
                evidence_binding_identity=(
                    _binding().evidence_binding_identity
                ),
            ),
            semantic_relationship_identity=semantic_identity,
            semantic_key=semantic_key,
            relationship_type=relationship_type,
            subject_candidate_identity="subject",
            object_identity="object",
        )

        assert relationship.relationship_type is relationship_type


def test_relationship_rejects_unrecognized_type_or_policy() -> None:
    with pytest.raises(ValueError, match="relationship_type"):
        replace(
            _relationship(),
            relationship_type="unknown",  # type: ignore[arg-type]
        )
    with pytest.raises(ValueError, match="completeness_policy"):
        replace(
            _relationship(),
            completeness_policy="unknown",  # type: ignore[arg-type]
        )


def test_relationship_identity_must_match_semantic_key_and_binding() -> None:
    with pytest.raises(
        ValueError,
        match="semantic_relationship_identity",
    ):
        replace(
            _relationship(),
            semantic_key=(
                RelationshipType.PATTERN_MEMBERSHIP.value,
                "different-subject",
                "session=London",
                _sha("a"),
            ),
            subject_candidate_identity="different-subject",
        )

    changed_reference = _reference(
        object_key=("LINEAGE_000002",),
    )
    changed_binding = _binding((changed_reference,))
    with pytest.raises(ValueError, match="record identity"):
        replace(
            _relationship(),
            evidence_binding=changed_binding,
        )


def test_relationship_rejects_subject_object_or_authority_mismatch() -> None:
    with pytest.raises(ValueError, match="semantic_key"):
        replace(
            _relationship(),
            subject_candidate_identity="different-subject",
        )
    with pytest.raises(ValueError, match="semantic_key"):
        replace(
            _relationship(),
            object_identity="different-object",
        )
    with pytest.raises(ValueError, match="authority"):
        replace(
            _relationship(),
            relationship_authority_identity=_sha("f"),
        )
