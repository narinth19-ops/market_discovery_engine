from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType

from src.research.provenance.canonical import compute_research_run_id


class RelationshipType(str, Enum):
    EXACT_MASK_EQUIVALENCE = "EXACT_MASK_EQUIVALENCE"
    EQUIVALENCE_REPRESENTATIVE = "EQUIVALENCE_REPRESENTATIVE"
    PARENT_LINEAGE = "PARENT_LINEAGE"
    PATTERN_MEMBERSHIP = "PATTERN_MEMBERSHIP"
    CLUSTER_MEMBERSHIP = "CLUSTER_MEMBERSHIP"


class RelationshipCompletenessPolicy(str, Enum):
    MANDATORY_COMPLETE = "MANDATORY_COMPLETE"
    OPTIONAL_RECONCILED_IF_PRESENT = (
        "OPTIONAL_RECONCILED_IF_PRESENT"
    )
    EXCLUDED = "EXCLUDED"


class RegistryDisposition(str, Enum):
    AUTHORITATIVE_VALIDATED_MEMBER = (
        "AUTHORITATIVE_VALIDATED_MEMBER"
    )
    NON_MEMBER = "NON_MEMBER"
    UNRESOLVED_MEMBERSHIP = "UNRESOLVED_MEMBERSHIP"


@dataclass(frozen=True)
class _RelationshipSemanticKeySchema:
    exact_length: int
    subject_index: int
    object_index: int
    contextual_indices: tuple[int, ...] = ()
    authority_indices: tuple[int, ...] = ()
    policy_indices: tuple[int, ...] = ()


_RELATIONSHIP_SEMANTIC_KEY_SCHEMAS = MappingProxyType({
    RelationshipType.EXACT_MASK_EQUIVALENCE: (
        _RelationshipSemanticKeySchema(
            exact_length=4,
            subject_index=1,
            object_index=2,
            contextual_indices=(3,),
        )
    ),
    RelationshipType.EQUIVALENCE_REPRESENTATIVE: (
        _RelationshipSemanticKeySchema(
            exact_length=5,
            subject_index=1,
            object_index=3,
            contextual_indices=(2,),
            policy_indices=(4,),
        )
    ),
    RelationshipType.PARENT_LINEAGE: (
        _RelationshipSemanticKeySchema(
            exact_length=4,
            subject_index=1,
            object_index=2,
            authority_indices=(3,),
        )
    ),
    RelationshipType.PATTERN_MEMBERSHIP: (
        _RelationshipSemanticKeySchema(
            exact_length=4,
            subject_index=1,
            object_index=2,
            authority_indices=(3,),
        )
    ),
    RelationshipType.CLUSTER_MEMBERSHIP: (
        _RelationshipSemanticKeySchema(
            exact_length=4,
            subject_index=1,
            object_index=2,
            authority_indices=(3,),
        )
    ),
})


def _require_nonempty(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name} must not be empty")


def _require_sha256(value: str, field_name: str) -> None:
    _require_nonempty(value, field_name)
    digest = value.removeprefix("sha256:")
    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(
            character not in "0123456789abcdef"
            for character in digest
        )
    ):
        raise ValueError(
            f"{field_name} must use sha256:<64 lowercase hex>"
        )


def _require_string_tuple(
    values: tuple[str, ...],
    field_name: str,
) -> None:
    if (
        not isinstance(values, tuple)
        or not values
        or any(
            not isinstance(value, str) or not value
            for value in values
        )
    ):
        raise ValueError(
            f"{field_name} must contain non-empty strings"
        )


def _require_enum(
    value: object,
    enum_type: type[Enum],
    field_name: str,
) -> None:
    if not isinstance(value, enum_type):
        raise ValueError(f"invalid {field_name}")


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


def _evidence_binding_identity(
    *,
    authority: str,
    references: tuple[
        AuthorityQualifiedEvidenceReference,
        ...,
    ],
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


def _member_record_identity(
    *,
    candidate: str,
    validation_authority: str,
    validation_record: str,
    provenance: str,
) -> str:
    return compute_research_run_id(
        {
            "candidate_identity": candidate,
            "provenance_identity": provenance,
            "validation_authority_identity": validation_authority,
            "validation_record_identity": validation_record,
        }
    )


def _semantic_relationship_identity(
    *,
    relationship_type: RelationshipType,
    semantic_key: tuple[str, ...],
) -> str:
    return compute_research_run_id(
        {
            "relationship_type": relationship_type.value,
            "semantic_key": list(semantic_key),
        }
    )


def _relationship_record_identity(
    *,
    semantic_identity: str,
    authority: str,
    completeness_policy: RelationshipCompletenessPolicy,
    evidence_binding_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "completeness_policy": completeness_policy.value,
            "evidence_binding_identity": evidence_binding_identity,
            "relationship_authority_identity": authority,
            "semantic_relationship_identity": semantic_identity,
        }
    )


@dataclass(frozen=True, order=True)
class AuthorityQualifiedEvidenceReference:
    evidence_authority_identity: str
    evidence_object_type: str
    evidence_object_key: tuple[str, ...]
    evidence_reference_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.evidence_authority_identity,
            "evidence_authority_identity",
        )
        _require_nonempty(
            self.evidence_object_type,
            "evidence_object_type",
        )
        _require_string_tuple(
            self.evidence_object_key,
            "evidence_object_key",
        )
        _require_sha256(
            self.evidence_reference_identity,
            "evidence_reference_identity",
        )
        expected_identity = _evidence_reference_identity(
            authority=self.evidence_authority_identity,
            object_type=self.evidence_object_type,
            object_key=self.evidence_object_key,
        )
        if self.evidence_reference_identity != expected_identity:
            raise ValueError(
                "evidence_reference_identity must commit to "
                "the authority, object type, and object key"
            )


@dataclass(frozen=True, order=True)
class RelationshipEvidenceBinding:
    evidence_authority_identity: str
    evidence_references: tuple[
        AuthorityQualifiedEvidenceReference,
        ...,
    ]
    evidence_binding_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.evidence_authority_identity,
            "evidence_authority_identity",
        )
        if (
            not isinstance(self.evidence_references, tuple)
            or not self.evidence_references
        ):
            raise ValueError(
                "evidence_references must not be empty"
            )
        reference_identities = tuple(
            reference.evidence_reference_identity
            for reference in self.evidence_references
        )
        if len(set(reference_identities)) != len(
            reference_identities
        ):
            raise ValueError(
                "evidence_references must not contain duplicate "
                "references"
            )
        if any(
            reference.evidence_authority_identity
            != self.evidence_authority_identity
            for reference in self.evidence_references
        ):
            raise ValueError(
                "every evidence reference must use the binding "
                "authority"
            )
        canonical_order = tuple(
            sorted(
                reference_identities,
                key=lambda identity: identity.encode("utf-8"),
            )
        )
        if reference_identities != canonical_order:
            raise ValueError(
                "evidence_references must use canonical order"
            )
        _require_sha256(
            self.evidence_binding_identity,
            "evidence_binding_identity",
        )
        expected_identity = _evidence_binding_identity(
            authority=self.evidence_authority_identity,
            references=self.evidence_references,
        )
        if self.evidence_binding_identity != expected_identity:
            raise ValueError(
                "evidence_binding_identity must commit to the "
                "complete evidence-reference collection"
            )


@dataclass(frozen=True, order=True)
class RegistryMemberRecordIdentity:
    registry_member_record_identity: str
    candidate_identity: str
    validation_authority_identity: str
    validation_record_identity: str
    provenance_identity: str

    def __post_init__(self) -> None:
        _require_nonempty(
            self.candidate_identity,
            "candidate_identity",
        )
        for field_name in (
            "registry_member_record_identity",
            "validation_authority_identity",
            "validation_record_identity",
            "provenance_identity",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        expected_identity = _member_record_identity(
            candidate=self.candidate_identity,
            validation_authority=(
                self.validation_authority_identity
            ),
            validation_record=self.validation_record_identity,
            provenance=self.provenance_identity,
        )
        if self.registry_member_record_identity != expected_identity:
            raise ValueError(
                "registry_member_record_identity must commit to "
                "the candidate and validation references"
            )


@dataclass(frozen=True, order=True)
class AuthoritativeMember:
    record_identity: RegistryMemberRecordIdentity
    candidate_identity: str
    validation_authority_identity: str
    validation_record_identity: str
    membership_disposition: RegistryDisposition
    provenance_identity: str

    def __post_init__(self) -> None:
        _require_nonempty(
            self.candidate_identity,
            "candidate_identity",
        )
        for field_name in (
            "validation_authority_identity",
            "validation_record_identity",
            "provenance_identity",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        _require_enum(
            self.membership_disposition,
            RegistryDisposition,
            "membership_disposition",
        )
        if (
            self.membership_disposition
            is not RegistryDisposition.AUTHORITATIVE_VALIDATED_MEMBER
        ):
            raise ValueError(
                "authoritative member requires authoritative "
                "disposition"
            )
        if (
            self.record_identity.candidate_identity
            != self.candidate_identity
            or self.record_identity.validation_authority_identity
            != self.validation_authority_identity
            or self.record_identity.validation_record_identity
            != self.validation_record_identity
            or self.record_identity.provenance_identity
            != self.provenance_identity
        ):
            raise ValueError(
                "authoritative member must match its record identity"
            )


@dataclass(frozen=True, order=True)
class DispositionRecord:
    candidate_identity: str
    disposition: RegistryDisposition
    disposition_authority_identity: str
    provenance_identity: str

    def __post_init__(self) -> None:
        _require_nonempty(
            self.candidate_identity,
            "candidate_identity",
        )
        _require_enum(
            self.disposition,
            RegistryDisposition,
            "disposition",
        )
        _require_sha256(
            self.disposition_authority_identity,
            "disposition_authority_identity",
        )
        _require_sha256(
            self.provenance_identity,
            "provenance_identity",
        )


@dataclass(frozen=True, order=True)
class RegistryRelationshipRecordIdentity:
    registry_relationship_record_identity: str
    semantic_relationship_identity: str
    relationship_authority_identity: str
    completeness_policy: RelationshipCompletenessPolicy
    evidence_binding_identity: str

    def __post_init__(self) -> None:
        for field_name in (
            "registry_relationship_record_identity",
            "semantic_relationship_identity",
            "relationship_authority_identity",
            "evidence_binding_identity",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        _require_enum(
            self.completeness_policy,
            RelationshipCompletenessPolicy,
            "completeness_policy",
        )
        expected_identity = _relationship_record_identity(
            semantic_identity=self.semantic_relationship_identity,
            authority=self.relationship_authority_identity,
            completeness_policy=self.completeness_policy,
            evidence_binding_identity=(
                self.evidence_binding_identity
            ),
        )
        if (
            self.registry_relationship_record_identity
            != expected_identity
        ):
            raise ValueError(
                "registry_relationship_record_identity must commit "
                "to semantic identity, authority, completeness, "
                "and evidence binding"
            )


@dataclass(frozen=True, order=True)
class CandidateRelationship:
    record_identity: RegistryRelationshipRecordIdentity
    semantic_relationship_identity: str
    semantic_key: tuple[str, ...]
    relationship_type: RelationshipType
    subject_candidate_identity: str
    object_identity: str
    relationship_authority_identity: str
    completeness_policy: RelationshipCompletenessPolicy
    evidence_binding: RelationshipEvidenceBinding

    def __post_init__(self) -> None:
        _require_enum(
            self.relationship_type,
            RelationshipType,
            "relationship_type",
        )
        _require_enum(
            self.completeness_policy,
            RelationshipCompletenessPolicy,
            "completeness_policy",
        )
        _require_nonempty(
            self.subject_candidate_identity,
            "subject_candidate_identity",
        )
        _require_nonempty(
            self.object_identity,
            "object_identity",
        )
        _require_sha256(
            self.relationship_authority_identity,
            "relationship_authority_identity",
        )
        _require_string_tuple(
            self.semantic_key,
            "semantic_key",
        )
        schema = _RELATIONSHIP_SEMANTIC_KEY_SCHEMAS[
            self.relationship_type
        ]
        if (
            len(self.semantic_key) != schema.exact_length
            or self.semantic_key[0] != self.relationship_type.value
            or self.semantic_key[schema.subject_index]
            != self.subject_candidate_identity
            or self.semantic_key[schema.object_index]
            != self.object_identity
        ):
            raise ValueError(
                "semantic_key must match the exact family-specific "
                "relationship schema"
            )
        for index in schema.authority_indices:
            _require_sha256(
                self.semantic_key[index],
                "semantic_key authority field",
            )
        for index in (
            *schema.contextual_indices,
            *schema.policy_indices,
        ):
            _require_nonempty(
                self.semantic_key[index],
                "semantic_key contextual field",
            )
        _require_sha256(
            self.semantic_relationship_identity,
            "semantic_relationship_identity",
        )
        expected_semantic_identity = (
            _semantic_relationship_identity(
                relationship_type=self.relationship_type,
                semantic_key=self.semantic_key,
            )
        )
        if (
            self.semantic_relationship_identity
            != expected_semantic_identity
        ):
            raise ValueError(
                "semantic_relationship_identity must commit to "
                "the relationship type and semantic key"
            )
        if (
            self.evidence_binding.evidence_authority_identity
            != self.relationship_authority_identity
        ):
            raise ValueError(
                "relationship and evidence binding authority must "
                "match"
            )
        if (
            self.record_identity.semantic_relationship_identity
            != self.semantic_relationship_identity
            or self.record_identity.relationship_authority_identity
            != self.relationship_authority_identity
            or self.record_identity.completeness_policy
            is not self.completeness_policy
            or self.record_identity.evidence_binding_identity
            != self.evidence_binding.evidence_binding_identity
        ):
            raise ValueError(
                "candidate relationship must match its record "
                "identity"
            )
