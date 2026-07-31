from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from src.research.analysis.registry_disposition_domain import (
    RegistryDisposition,
    RelationshipCompletenessPolicy,
    RelationshipType,
)


def _require_nonempty(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name} must not be empty")


def _require_sha256(value: str, field_name: str) -> None:
    _require_nonempty(value, field_name)
    digest = value.removeprefix("sha256:")
    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(character not in "0123456789abcdef" for character in digest)
    ):
        raise ValueError(
            f"{field_name} must use sha256:<64 lowercase hex>"
        )


def _require_version(value: int, field_name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{field_name} must be a positive version")


def _require_count(value: int, field_name: str, *, positive: bool = False) -> None:
    minimum = 1 if positive else 0
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or value < minimum
    ):
        qualifier = "positive" if positive else "non-negative"
        raise ValueError(f"{field_name} must be a {qualifier} integer")


def _require_enum(value: object, enum_type: type[Enum], field_name: str) -> None:
    if not isinstance(value, enum_type):
        raise ValueError(f"{field_name} must be a valid enum value")


def _require_nonempty_string_tuple(
    values: tuple[str, ...], field_name: str
) -> None:
    if (
        not isinstance(values, tuple)
        or not values
        or any(not isinstance(value, str) or not value for value in values)
    ):
        raise ValueError(f"{field_name} must contain non-empty strings")


@dataclass(frozen=True, order=True)
class PublishedRegistryMember:
    registry_member_record_identity: str
    candidate_identity: str
    validation_authority_identity: str
    validation_record_identity: str
    membership_disposition: RegistryDisposition
    provenance_identity: str

    def __post_init__(self) -> None:
        _require_nonempty(self.candidate_identity, "candidate_identity")
        for field_name in (
            "registry_member_record_identity",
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
                "published registry member requires authoritative disposition"
            )


@dataclass(frozen=True, order=True)
class PublishedDisposition:
    published_disposition_identity: str
    candidate_identity: str
    disposition: RegistryDisposition
    disposition_authority_identity: str
    provenance_identity: str
    identity_contract_version: int

    def __post_init__(self) -> None:
        _require_nonempty(self.candidate_identity, "candidate_identity")
        for field_name in (
            "published_disposition_identity",
            "disposition_authority_identity",
            "provenance_identity",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        _require_enum(self.disposition, RegistryDisposition, "disposition")
        _require_version(
            self.identity_contract_version, "identity_contract_version"
        )


@dataclass(frozen=True, order=True)
class PublishedEvidenceReference:
    evidence_reference_identity: str
    evidence_authority_identity: str
    evidence_object_type: str
    evidence_object_key: tuple[str, ...]

    def __post_init__(self) -> None:
        _require_sha256(
            self.evidence_reference_identity,
            "evidence_reference_identity",
        )
        _require_sha256(
            self.evidence_authority_identity,
            "evidence_authority_identity",
        )
        _require_nonempty(
            self.evidence_object_type, "evidence_object_type"
        )
        _require_nonempty_string_tuple(
            self.evidence_object_key, "evidence_object_key"
        )


@dataclass(frozen=True, order=True)
class PublishedEvidenceBinding:
    evidence_binding_identity: str
    evidence_authority_identity: str
    witness_count: int

    def __post_init__(self) -> None:
        _require_sha256(
            self.evidence_binding_identity, "evidence_binding_identity"
        )
        _require_sha256(
            self.evidence_authority_identity,
            "evidence_authority_identity",
        )
        _require_count(self.witness_count, "witness_count", positive=True)


@dataclass(frozen=True, order=True)
class PublishedEvidenceBindingMember:
    binding_member_identity: str
    evidence_binding_identity: str
    evidence_reference_identity: str
    witness_ordinal: int
    identity_contract_version: int

    def __post_init__(self) -> None:
        for field_name in (
            "binding_member_identity",
            "evidence_binding_identity",
            "evidence_reference_identity",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        _require_count(self.witness_ordinal, "witness_ordinal")
        _require_version(
            self.identity_contract_version, "identity_contract_version"
        )


@dataclass(frozen=True, order=True)
class PublishedRelationship:
    registry_relationship_record_identity: str
    semantic_relationship_identity: str
    relationship_type: RelationshipType
    semantic_key: tuple[str, ...]
    subject_candidate_identity: str
    object_identity: str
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
            self.relationship_type, RelationshipType, "relationship_type"
        )
        _require_enum(
            self.completeness_policy,
            RelationshipCompletenessPolicy,
            "completeness_policy",
        )
        _require_nonempty_string_tuple(self.semantic_key, "semantic_key")
        if self.semantic_key[0] != self.relationship_type.value:
            raise ValueError(
                "semantic_key must identify the relationship type"
            )
        _require_nonempty(
            self.subject_candidate_identity,
            "subject_candidate_identity",
        )
        _require_nonempty(self.object_identity, "object_identity")


@dataclass(frozen=True, order=True)
class PublicationSummary:
    publication_summary_identity: str
    source_reconciled_registry_identity: str
    member_count: int
    disposition_count: int
    relationship_count: int
    evidence_reference_count: int
    evidence_binding_count: int
    evidence_binding_member_count: int
    identity_contract_version: int

    def __post_init__(self) -> None:
        _require_sha256(
            self.publication_summary_identity,
            "publication_summary_identity",
        )
        _require_sha256(
            self.source_reconciled_registry_identity,
            "source_reconciled_registry_identity",
        )
        for field_name in (
            "member_count",
            "disposition_count",
            "relationship_count",
            "evidence_reference_count",
            "evidence_binding_count",
            "evidence_binding_member_count",
        ):
            _require_count(getattr(self, field_name), field_name)
        _require_version(
            self.identity_contract_version, "identity_contract_version"
        )


@dataclass(frozen=True, order=True)
class PublicationProvenanceReference:
    publication_provenance_identity: str
    source_reconciled_registry_identity: str
    registry_aggregate_identity: str
    authority_inventory_identity: str
    attested_reconciliation_identity: str
    publication_schema_version: int
    identity_contract_version: int

    def __post_init__(self) -> None:
        for field_name in (
            "publication_provenance_identity",
            "source_reconciled_registry_identity",
            "registry_aggregate_identity",
            "authority_inventory_identity",
            "attested_reconciliation_identity",
        ):
            _require_sha256(getattr(self, field_name), field_name)
        _require_version(
            self.publication_schema_version, "publication_schema_version"
        )
        _require_version(
            self.identity_contract_version, "identity_contract_version"
        )


@dataclass(frozen=True)
class PublicationAggregate:
    publication_aggregate_identity: str
    source_reconciled_registry_identity: str
    publication_schema_version: int
    identity_contract_version: int
    members: tuple[PublishedRegistryMember, ...]
    dispositions: tuple[PublishedDisposition, ...]
    relationships: tuple[PublishedRelationship, ...]
    evidence_references: tuple[PublishedEvidenceReference, ...]
    evidence_bindings: tuple[PublishedEvidenceBinding, ...]
    evidence_binding_members: tuple[PublishedEvidenceBindingMember, ...]
    summary: PublicationSummary
    provenance: PublicationProvenanceReference

    def __post_init__(self) -> None:
        _require_sha256(
            self.publication_aggregate_identity,
            "publication_aggregate_identity",
        )
        _require_sha256(
            self.source_reconciled_registry_identity,
            "source_reconciled_registry_identity",
        )
        _require_version(
            self.publication_schema_version, "publication_schema_version"
        )
        _require_version(
            self.identity_contract_version, "identity_contract_version"
        )
        collections = (
            (
                self.members,
                PublishedRegistryMember,
                "registry_member_record_identity",
                "members",
            ),
            (
                self.dispositions,
                PublishedDisposition,
                "published_disposition_identity",
                "dispositions",
            ),
            (
                self.relationships,
                PublishedRelationship,
                "registry_relationship_record_identity",
                "relationships",
            ),
            (
                self.evidence_references,
                PublishedEvidenceReference,
                "evidence_reference_identity",
                "evidence_references",
            ),
            (
                self.evidence_bindings,
                PublishedEvidenceBinding,
                "evidence_binding_identity",
                "evidence_bindings",
            ),
        )
        for values, expected_type, identity_field, name in collections:
            self._validate_collection(
                values, expected_type, identity_field, name
            )
        self._validate_binding_members()
        self._validate_foreign_keys()
        self._validate_summary_and_provenance()

    @staticmethod
    def _validate_collection(
        values: tuple[object, ...],
        expected_type: type[object],
        identity_field: str,
        name: str,
    ) -> None:
        if not isinstance(values, tuple) or any(
            not isinstance(value, expected_type) for value in values
        ):
            raise ValueError(f"{name} must contain the expected object type")
        identities = tuple(
            getattr(value, identity_field) for value in values
        )
        if len(set(identities)) != len(identities):
            raise ValueError(f"duplicate identity in {name}")
        if identities != tuple(
            sorted(identities, key=lambda value: value.encode("utf-8"))
        ):
            raise ValueError(f"{name} must use canonical order")

    def _validate_binding_members(self) -> None:
        values = self.evidence_binding_members
        if not isinstance(values, tuple) or any(
            not isinstance(value, PublishedEvidenceBindingMember)
            for value in values
        ):
            raise ValueError(
                "evidence_binding_members must contain the expected object type"
            )
        identities = tuple(value.binding_member_identity for value in values)
        if len(set(identities)) != len(identities):
            raise ValueError(
                "duplicate identity in evidence_binding_members"
            )
        keys = tuple(
            (
                value.evidence_binding_identity,
                value.witness_ordinal,
                value.binding_member_identity,
            )
            for value in values
        )
        if len(set(keys)) != len(keys):
            raise ValueError("duplicate evidence binding member")
        if keys != tuple(sorted(keys)):
            raise ValueError(
                "evidence_binding_members must use canonical order"
            )

    def _validate_foreign_keys(self) -> None:
        binding_ids = {
            value.evidence_binding_identity
            for value in self.evidence_bindings
        }
        reference_ids = {
            value.evidence_reference_identity
            for value in self.evidence_references
        }
        member_candidates = {
            value.candidate_identity for value in self.members
        }
        disposition_candidates = [
            value.candidate_identity for value in self.dispositions
        ]
        if len(set(disposition_candidates)) != len(disposition_candidates):
            raise ValueError("duplicate candidate disposition")
        if not member_candidates.issubset(disposition_candidates):
            raise ValueError("member lacks published disposition")
        dispositions = {
            value.candidate_identity: value.disposition
            for value in self.dispositions
        }
        if any(
            dispositions[member.candidate_identity]
            is not member.membership_disposition
            for member in self.members
        ):
            raise ValueError("member and disposition disagree")
        if any(
            value.evidence_binding_identity not in binding_ids
            for value in self.relationships
        ):
            raise ValueError("relationship references unknown binding")
        if any(
            value.subject_candidate_identity not in dispositions
            for value in self.relationships
        ):
            raise ValueError("relationship subject is not published")
        if any(
            value.evidence_binding_identity not in binding_ids
            for value in self.evidence_binding_members
        ):
            raise ValueError("binding member references unknown binding")
        if any(
            value.evidence_reference_identity not in reference_ids
            for value in self.evidence_binding_members
        ):
            raise ValueError("binding member references unknown reference")

        members_by_binding: dict[
            str, list[PublishedEvidenceBindingMember]
        ] = {identity: [] for identity in binding_ids}
        for value in self.evidence_binding_members:
            members_by_binding[value.evidence_binding_identity].append(value)
        used_bindings = {
            value.evidence_binding_identity for value in self.relationships
        }
        if binding_ids != used_bindings:
            raise ValueError("orphan evidence binding")
        used_references = {
            value.evidence_reference_identity
            for value in self.evidence_binding_members
        }
        if reference_ids != used_references:
            raise ValueError("orphan evidence reference")
        bindings = {
            value.evidence_binding_identity: value
            for value in self.evidence_bindings
        }
        references = {
            value.evidence_reference_identity: value
            for value in self.evidence_references
        }
        for binding_identity, binding_members in members_by_binding.items():
            ordinals = tuple(
                member.witness_ordinal for member in binding_members
            )
            if ordinals != tuple(range(len(binding_members))):
                raise ValueError(
                    "witness ordinals must be contiguous from zero"
                )
            if len(binding_members) != bindings[binding_identity].witness_count:
                raise ValueError("binding witness count mismatch")
            if any(
                references[member.evidence_reference_identity]
                .evidence_authority_identity
                != bindings[binding_identity].evidence_authority_identity
                for member in binding_members
            ):
                raise ValueError("binding and reference authority mismatch")

    def _validate_summary_and_provenance(self) -> None:
        if not isinstance(self.summary, PublicationSummary):
            raise ValueError("summary has invalid type")
        if not isinstance(
            self.provenance, PublicationProvenanceReference
        ):
            raise ValueError("provenance has invalid type")
        expected_counts = (
            len(self.members),
            len(self.dispositions),
            len(self.relationships),
            len(self.evidence_references),
            len(self.evidence_bindings),
            len(self.evidence_binding_members),
        )
        observed_counts = (
            self.summary.member_count,
            self.summary.disposition_count,
            self.summary.relationship_count,
            self.summary.evidence_reference_count,
            self.summary.evidence_binding_count,
            self.summary.evidence_binding_member_count,
        )
        if observed_counts != expected_counts:
            raise ValueError("publication summary count mismatch")
        if (
            self.summary.source_reconciled_registry_identity
            != self.source_reconciled_registry_identity
        ):
            raise ValueError("summary source identity mismatch")
        if (
            self.provenance.source_reconciled_registry_identity
            != self.source_reconciled_registry_identity
        ):
            raise ValueError("provenance source identity mismatch")
        if (
            self.provenance.publication_schema_version
            != self.publication_schema_version
        ):
            raise ValueError("provenance schema version mismatch")
