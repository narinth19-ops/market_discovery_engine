from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass

from src.research.analysis.candidate_mask_equivalence_domain import (
    CandidateMaskEquivalenceGroup,
    CandidateMaskEquivalenceMember,
    CandidateRepresentativeAssignment,
)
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
from src.research.candidate.canonical import canonical_candidate_name
from src.research.candidate.parser import CandidateParser
from src.research.provenance.canonical import compute_research_run_id


_MANDATORY = RelationshipCompletenessPolicy.MANDATORY_COMPLETE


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


@dataclass(frozen=True, order=True)
class ValidatedCandidateAuthorityRecord:
    candidate_identity: str
    validation_authority_identity: str
    validation_record_identity: str
    provenance_identity: str

    def __post_init__(self) -> None:
        _require_nonempty(self.candidate_identity, "candidate_identity")
        for field_name in (
            "validation_authority_identity",
            "validation_record_identity",
            "provenance_identity",
        ):
            _require_sha256(getattr(self, field_name), field_name)


@dataclass(frozen=True, order=True)
class ParentLineageAuthorityRecord:
    source_record_identity: str
    authority_identity: str
    child_candidate: str
    child_depth: int
    removed_property_name: str
    removed_property_value: str
    parent_candidate: str
    parent_depth: int
    child_source_run_id: str
    contract_version: str
    canonicalization_version: str

    def __post_init__(self) -> None:
        _require_sha256(self.source_record_identity, "source_record_identity")
        _require_sha256(self.authority_identity, "authority_identity")
        _require_sha256(self.child_source_run_id, "child_source_run_id")
        for field_name in (
            "child_candidate",
            "removed_property_name",
            "removed_property_value",
            "parent_candidate",
            "contract_version",
            "canonicalization_version",
        ):
            _require_nonempty(getattr(self, field_name), field_name)
        if (
            isinstance(self.child_depth, bool)
            or not isinstance(self.child_depth, int)
            or self.child_depth < 1
            or isinstance(self.parent_depth, bool)
            or not isinstance(self.parent_depth, int)
            or self.parent_depth < 0
        ):
            raise ValueError("parent depths must be valid integers")
        if self.child_depth != self.parent_depth + 1:
            raise ValueError("parent row must describe an immediate parent")
        if self.source_record_identity != compute_research_run_id(
            self.identity_payload()
        ):
            raise ValueError(
                "source_record_identity must commit to parent row content"
            )

    def identity_payload(self) -> dict[str, object]:
        return {
            "child_candidate": self.child_candidate,
            "child_depth": self.child_depth,
            "removed_property_name": self.removed_property_name,
            "removed_property_value": self.removed_property_value,
            "parent_candidate": self.parent_candidate,
            "parent_depth": self.parent_depth,
            "child_source_run_id": self.child_source_run_id,
            "contract_version": self.contract_version,
            "canonicalization_version": self.canonicalization_version,
        }

    def evidence_object_key(self) -> tuple[str, ...]:
        return (
            self.child_candidate,
            str(self.child_depth),
            self.removed_property_name,
            self.removed_property_value,
            self.parent_candidate,
            str(self.parent_depth),
            self.child_source_run_id,
            self.contract_version,
            self.canonicalization_version,
        )


@dataclass(frozen=True, order=True)
class PatternClusterLineageAuthorityRecord:
    source_record_identity: str
    authority_identity: str
    lineage_id: str
    candidate_identity: str
    membership_status: str
    pattern_identity: str | None
    cluster_identity: str | None

    def __post_init__(self) -> None:
        _require_sha256(self.source_record_identity, "source_record_identity")
        _require_sha256(self.authority_identity, "authority_identity")
        for field_name in (
            "lineage_id",
            "candidate_identity",
            "membership_status",
        ):
            _require_nonempty(getattr(self, field_name), field_name)
        if self.membership_status == "matched":
            _require_nonempty(self.pattern_identity, "pattern_identity")
            _require_nonempty(self.cluster_identity, "cluster_identity")
        elif self.pattern_identity is not None or self.cluster_identity is not None:
            raise ValueError(
                "unmatched lineage cannot contain pattern or cluster identity"
            )
        if self.source_record_identity != compute_research_run_id(
            self.identity_payload()
        ):
            raise ValueError(
                "source_record_identity must commit to lineage row content"
            )

    def identity_payload(self) -> dict[str, object]:
        return {
            "lineage_id": self.lineage_id,
            "candidate_identity": self.candidate_identity,
            "membership_status": self.membership_status,
            "pattern_identity": self.pattern_identity,
            "cluster_identity": self.cluster_identity,
        }


@dataclass(frozen=True)
class RegistryDispositionRegistry:
    authoritative_members: tuple[AuthoritativeMember, ...]
    disposition_records: tuple[DispositionRecord, ...]
    exact_mask_equivalence_relationships: tuple[
        CandidateRelationship, ...
    ]
    equivalence_representative_relationships: tuple[
        CandidateRelationship, ...
    ]
    parent_lineage_relationships: tuple[CandidateRelationship, ...]
    pattern_membership_relationships: tuple[
        CandidateRelationship, ...
    ]
    cluster_membership_relationships: tuple[
        CandidateRelationship, ...
    ]


class RegistryDispositionBuilder:
    def __init__(self) -> None:
        self._parser = CandidateParser()

    def build(
        self,
        *,
        validated_records: Iterable[ValidatedCandidateAuthorityRecord],
        equivalence_authority_identity: str,
        equivalence_groups: Iterable[CandidateMaskEquivalenceGroup],
        equivalence_members: Iterable[CandidateMaskEquivalenceMember],
        representative_authority_identity: str,
        representative_policy_identity: str,
        representative_assignments: Iterable[
            CandidateRepresentativeAssignment
        ],
        disposition_authority_identity: str,
        parent_authority_identity: str,
        lineage_authority_identity: str,
        parent_rows: Iterable[ParentLineageAuthorityRecord],
        lineage_rows: Iterable[PatternClusterLineageAuthorityRecord],
    ) -> RegistryDispositionRegistry:
        for value, name in (
            (equivalence_authority_identity, "equivalence authority"),
            (representative_authority_identity, "representative authority"),
            (representative_policy_identity, "representative policy"),
            (disposition_authority_identity, "disposition authority"),
            (parent_authority_identity, "parent authority"),
            (lineage_authority_identity, "lineage authority"),
        ):
            _require_sha256(value, name)

        validation = self._validation_records(validated_records)
        validated = frozenset(validation)
        groups, members_by_group, group_by_candidate = self._equivalence(
            equivalence_groups, equivalence_members
        )
        for candidate in validated:
            if candidate not in group_by_candidate:
                raise ValueError(
                    "validated candidate missing an equivalence group"
                )

        validated_groups = {
            group_by_candidate[candidate] for candidate in validated
        }
        evaluated = frozenset(
            candidate
            for group_identity in validated_groups
            for candidate in groups[group_identity].member_candidates
            if candidate not in validated
        )

        assignments = self._representatives(
            representative_assignments,
            groups=groups,
            required_groups=validated_groups,
            representative_policy_identity=representative_policy_identity,
        )
        checked_parents = self._source_rows(
            parent_rows, ParentLineageAuthorityRecord, "parent"
        )
        checked_lineage = self._source_rows(
            lineage_rows, PatternClusterLineageAuthorityRecord, "lineage"
        )
        self._require_authority(
            checked_parents, parent_authority_identity, "parent"
        )
        self._require_authority(
            checked_lineage, lineage_authority_identity, "lineage"
        )

        authoritative_members = tuple(
            self._member(validation[candidate])
            for candidate in sorted(validated)
        )
        dispositions = tuple(
            DispositionRecord(
                candidate_identity=candidate,
                disposition=(
                    RegistryDisposition.AUTHORITATIVE_VALIDATED_MEMBER
                    if candidate in validated
                    else RegistryDisposition.NON_MEMBER
                ),
                disposition_authority_identity=(
                    disposition_authority_identity
                ),
                provenance_identity=compute_research_run_id(
                    {
                        "candidate_identity": candidate,
                        "disposition": (
                            RegistryDisposition
                            .AUTHORITATIVE_VALIDATED_MEMBER.value
                            if candidate in validated
                            else RegistryDisposition.NON_MEMBER.value
                        ),
                        "disposition_authority_identity": (
                            disposition_authority_identity
                        ),
                    }
                ),
            )
            for candidate in sorted(validated | evaluated)
        )

        exact = []
        representative = []
        for group_identity in sorted(validated_groups):
            group = groups[group_identity]
            validated_in_group = tuple(
                candidate
                for candidate in group.member_candidates
                if candidate in validated
            )
            evaluated_in_group = tuple(
                candidate
                for candidate in group.member_candidates
                if candidate in evaluated
            )
            for subject in validated_in_group:
                for object_identity in evaluated_in_group:
                    references = (
                        self._reference(
                            equivalence_authority_identity,
                            "candidate_mask_equivalence_group",
                            (group_identity,),
                        ),
                        self._reference(
                            equivalence_authority_identity,
                            "candidate_mask_equivalence_member",
                            self._member_key(
                                members_by_group[group_identity][subject]
                            ),
                        ),
                        self._reference(
                            equivalence_authority_identity,
                            "candidate_mask_equivalence_member",
                            self._member_key(
                                members_by_group[group_identity][
                                    object_identity
                                ]
                            ),
                        ),
                    )
                    exact.append(
                        self._relationship(
                            RelationshipType.EXACT_MASK_EQUIVALENCE,
                            (
                                RelationshipType
                                .EXACT_MASK_EQUIVALENCE.value,
                                subject,
                                object_identity,
                                group_identity,
                            ),
                            subject,
                            object_identity,
                            equivalence_authority_identity,
                            references,
                        )
                    )

                assignment = assignments[group_identity]
                representative.append(
                    self._relationship(
                        RelationshipType.EQUIVALENCE_REPRESENTATIVE,
                        (
                            RelationshipType
                            .EQUIVALENCE_REPRESENTATIVE.value,
                            subject,
                            group_identity,
                            assignment.representative_candidate,
                            representative_policy_identity,
                        ),
                        subject,
                        assignment.representative_candidate,
                        representative_authority_identity,
                        (
                            self._reference(
                                representative_authority_identity,
                                "candidate_representative_assignment",
                                (assignment.assignment_identity_sha256,),
                            ),
                        ),
                    )
                )

        parents = []
        for row in checked_parents:
            if row.child_candidate not in validated:
                continue
            self._canonical_candidate(row.child_candidate)
            self._canonical_candidate(row.parent_candidate)
            parents.append(
                self._relationship(
                    RelationshipType.PARENT_LINEAGE,
                    (
                        RelationshipType.PARENT_LINEAGE.value,
                        row.child_candidate,
                        row.parent_candidate,
                        row.authority_identity,
                    ),
                    row.child_candidate,
                    row.parent_candidate,
                    row.authority_identity,
                    (
                        self._reference(
                            row.authority_identity,
                            "parent_evidence_lattice_row",
                            row.evidence_object_key(),
                        ),
                    ),
                )
            )

        patterns = []
        cluster_rows: dict[
            tuple[str, str, str], list[PatternClusterLineageAuthorityRecord]
        ] = defaultdict(list)
        for row in checked_lineage:
            if (
                row.membership_status != "matched"
                or row.candidate_identity not in validated
            ):
                continue
            assert row.pattern_identity is not None
            assert row.cluster_identity is not None
            self._canonical_candidate(row.candidate_identity)
            reference = self._reference(
                row.authority_identity,
                "candidate_pattern_lineage_row",
                (row.lineage_id,),
            )
            patterns.append(
                self._relationship(
                    RelationshipType.PATTERN_MEMBERSHIP,
                    (
                        RelationshipType.PATTERN_MEMBERSHIP.value,
                        row.candidate_identity,
                        row.pattern_identity,
                        row.authority_identity,
                    ),
                    row.candidate_identity,
                    row.pattern_identity,
                    row.authority_identity,
                    (reference,),
                )
            )
            cluster_rows[
                (
                    row.candidate_identity,
                    row.cluster_identity,
                    row.authority_identity,
                )
            ].append(row)

        clusters = []
        for (candidate, cluster, authority), rows in sorted(
            cluster_rows.items()
        ):
            clusters.append(
                self._relationship(
                    RelationshipType.CLUSTER_MEMBERSHIP,
                    (
                        RelationshipType.CLUSTER_MEMBERSHIP.value,
                        candidate,
                        cluster,
                        authority,
                    ),
                    candidate,
                    cluster,
                    authority,
                    tuple(
                        self._reference(
                            authority,
                            "candidate_pattern_lineage_row",
                            (row.lineage_id,),
                        )
                        for row in rows
                    ),
                )
            )

        collections = (
            tuple(exact),
            tuple(representative),
            tuple(parents),
            tuple(patterns),
            tuple(clusters),
        )
        ordered = tuple(
            self._ordered_unique_relationships(collection)
            for collection in collections
        )
        return RegistryDispositionRegistry(
            authoritative_members=authoritative_members,
            disposition_records=dispositions,
            exact_mask_equivalence_relationships=ordered[0],
            equivalence_representative_relationships=ordered[1],
            parent_lineage_relationships=ordered[2],
            pattern_membership_relationships=ordered[3],
            cluster_membership_relationships=ordered[4],
        )

    def _validation_records(
        self,
        records: Iterable[ValidatedCandidateAuthorityRecord],
    ) -> dict[str, ValidatedCandidateAuthorityRecord]:
        result = {}
        for record in records:
            if not isinstance(record, ValidatedCandidateAuthorityRecord):
                raise ValueError("validation record has invalid type")
            self._canonical_candidate(record.candidate_identity)
            if record.candidate_identity in result:
                raise ValueError("duplicate validation identity")
            result[record.candidate_identity] = record
        if not result:
            raise ValueError("validated population must not be empty")
        return result

    def _equivalence(
        self,
        group_records: Iterable[CandidateMaskEquivalenceGroup],
        member_records: Iterable[CandidateMaskEquivalenceMember],
    ) -> tuple[
        dict[str, CandidateMaskEquivalenceGroup],
        dict[str, dict[str, CandidateMaskEquivalenceMember]],
        dict[str, str],
    ]:
        groups = {}
        for group in group_records:
            if not isinstance(group, CandidateMaskEquivalenceGroup):
                raise ValueError("equivalence group has invalid type")
            if group.group_identity_sha256 in groups:
                raise ValueError("duplicate equivalence group identity")
            groups[group.group_identity_sha256] = group

        members_by_group: dict[
            str, dict[str, CandidateMaskEquivalenceMember]
        ] = defaultdict(dict)
        group_by_candidate = {}
        for member in member_records:
            if not isinstance(member, CandidateMaskEquivalenceMember):
                raise ValueError("equivalence member has invalid type")
            if member.group_identity_sha256 not in groups:
                raise ValueError("equivalence member has unknown group")
            group_members = members_by_group[member.group_identity_sha256]
            if member.candidate in group_members:
                raise ValueError("duplicate equivalence member identity")
            if member.candidate in group_by_candidate:
                raise ValueError("candidate assigned to multiple groups")
            self._canonical_candidate(member.candidate)
            group_members[member.candidate] = member
            group_by_candidate[member.candidate] = (
                member.group_identity_sha256
            )

        for identity, group in groups.items():
            actual = members_by_group.get(identity, {})
            if tuple(sorted(actual)) != group.member_candidates:
                raise ValueError(
                    "equivalence members do not match declared group"
                )
            expected_ordinals = tuple(range(len(group.member_candidates)))
            actual_ordinals = tuple(
                actual[candidate].member_ordinal
                for candidate in group.member_candidates
            )
            if actual_ordinals != expected_ordinals:
                raise ValueError(
                    "equivalence member ordinals are inconsistent"
                )
        return groups, members_by_group, group_by_candidate

    def _representatives(
        self,
        records: Iterable[CandidateRepresentativeAssignment],
        *,
        groups: dict[str, CandidateMaskEquivalenceGroup],
        required_groups: set[str],
        representative_policy_identity: str,
    ) -> dict[str, CandidateRepresentativeAssignment]:
        del representative_policy_identity
        result = {}
        for record in records:
            if not isinstance(record, CandidateRepresentativeAssignment):
                raise ValueError("representative assignment has invalid type")
            if record.group_identity_sha256 in result:
                raise ValueError("duplicate representative assignment")
            group = groups.get(record.group_identity_sha256)
            if group is None:
                raise ValueError(
                    "representative assignment has unknown group"
                )
            if record.member_candidates != group.member_candidates:
                raise ValueError(
                    "representative assignment members mismatch group"
                )
            if record.representative_candidate not in group.member_candidates:
                raise ValueError("representative outside declared group")
            result[record.group_identity_sha256] = record
        missing = required_groups - set(result)
        if missing:
            raise ValueError("missing representative assignment")
        unexpected = set(result) - required_groups
        if unexpected:
            raise ValueError("unexpected representative assignment")
        return result

    def _source_rows(self, rows, expected_type, label):
        result = []
        seen = set()
        for row in rows:
            if not isinstance(row, expected_type):
                raise ValueError(f"{label} row has invalid type")
            if row.source_record_identity in seen:
                raise ValueError(f"duplicate {label} source identity")
            seen.add(row.source_record_identity)
            result.append(row)
        return tuple(sorted(result))

    def _require_authority(
        self, rows, expected_authority: str, label: str
    ) -> None:
        if any(
            row.authority_identity != expected_authority for row in rows
        ):
            raise ValueError(f"{label} authority mismatch")

    def _member(
        self, record: ValidatedCandidateAuthorityRecord
    ) -> AuthoritativeMember:
        identity = compute_research_run_id(
            {
                "candidate_identity": record.candidate_identity,
                "provenance_identity": record.provenance_identity,
                "validation_authority_identity": (
                    record.validation_authority_identity
                ),
                "validation_record_identity": (
                    record.validation_record_identity
                ),
            }
        )
        record_identity = RegistryMemberRecordIdentity(
            registry_member_record_identity=identity,
            candidate_identity=record.candidate_identity,
            validation_authority_identity=(
                record.validation_authority_identity
            ),
            validation_record_identity=record.validation_record_identity,
            provenance_identity=record.provenance_identity,
        )
        return AuthoritativeMember(
            record_identity=record_identity,
            candidate_identity=record.candidate_identity,
            validation_authority_identity=(
                record.validation_authority_identity
            ),
            validation_record_identity=record.validation_record_identity,
            membership_disposition=(
                RegistryDisposition.AUTHORITATIVE_VALIDATED_MEMBER
            ),
            provenance_identity=record.provenance_identity,
        )

    def _canonical_candidate(self, candidate: str) -> None:
        try:
            parsed = self._parser.parse(candidate)
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"invalid canonical candidate: {candidate!r}"
            ) from error
        if canonical_candidate_name(parsed) != candidate:
            raise ValueError(
                f"invalid canonical candidate: {candidate!r}"
            )

    def _member_key(
        self, member: CandidateMaskEquivalenceMember
    ) -> tuple[str, ...]:
        return (
            member.group_identity_sha256,
            member.candidate,
            str(member.member_ordinal),
        )

    def _reference(
        self,
        authority: str,
        object_type: str,
        object_key: tuple[str, ...],
    ) -> AuthorityQualifiedEvidenceReference:
        identity = compute_research_run_id(
            {
                "evidence_authority_identity": authority,
                "evidence_object_key": list(object_key),
                "evidence_object_type": object_type,
            }
        )
        return AuthorityQualifiedEvidenceReference(
            evidence_authority_identity=authority,
            evidence_object_type=object_type,
            evidence_object_key=object_key,
            evidence_reference_identity=identity,
        )

    def _relationship(
        self,
        relationship_type: RelationshipType,
        semantic_key: tuple[str, ...],
        subject: str,
        object_identity: str,
        authority: str,
        references: tuple[AuthorityQualifiedEvidenceReference, ...],
    ) -> CandidateRelationship:
        ordered_references = tuple(
            sorted(
                references,
                key=lambda reference: (
                    reference.evidence_reference_identity.encode("utf-8")
                ),
            )
        )
        binding_identity = compute_research_run_id(
            {
                "evidence_authority_identity": authority,
                "evidence_reference_identities": [
                    reference.evidence_reference_identity
                    for reference in ordered_references
                ],
            }
        )
        binding = RelationshipEvidenceBinding(
            evidence_authority_identity=authority,
            evidence_references=ordered_references,
            evidence_binding_identity=binding_identity,
        )
        semantic_identity = compute_research_run_id(
            {
                "relationship_type": relationship_type.value,
                "semantic_key": list(semantic_key),
            }
        )
        record_identity_value = compute_research_run_id(
            {
                "completeness_policy": _MANDATORY.value,
                "evidence_binding_identity": binding_identity,
                "relationship_authority_identity": authority,
                "semantic_relationship_identity": semantic_identity,
            }
        )
        record_identity = RegistryRelationshipRecordIdentity(
            registry_relationship_record_identity=record_identity_value,
            semantic_relationship_identity=semantic_identity,
            relationship_authority_identity=authority,
            completeness_policy=_MANDATORY,
            evidence_binding_identity=binding_identity,
        )
        return CandidateRelationship(
            record_identity=record_identity,
            semantic_relationship_identity=semantic_identity,
            semantic_key=semantic_key,
            relationship_type=relationship_type,
            subject_candidate_identity=subject,
            object_identity=object_identity,
            relationship_authority_identity=authority,
            completeness_policy=_MANDATORY,
            evidence_binding=binding,
        )

    def _ordered_unique_relationships(
        self, relationships: tuple[CandidateRelationship, ...]
    ) -> tuple[CandidateRelationship, ...]:
        seen = set()
        for relationship in relationships:
            if relationship.semantic_key in seen:
                raise ValueError("duplicate relationship semantic key")
            seen.add(relationship.semantic_key)
        return tuple(
            sorted(
                relationships,
                key=lambda relationship: relationship.semantic_key,
            )
        )
