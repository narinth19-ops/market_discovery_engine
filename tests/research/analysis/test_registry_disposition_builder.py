from __future__ import annotations

from dataclasses import replace

import pytest

from src.research.analysis.candidate_mask_equivalence_domain import (
    CandidateMaskEquivalenceGroup,
    CandidateMaskEquivalenceMember,
    CandidateRepresentativeAssignment,
)
from src.research.analysis.registry_disposition_builder import (
    ParentLineageAuthorityRecord,
    PatternClusterLineageAuthorityRecord,
    RegistryDispositionBuilder,
    ValidatedCandidateAuthorityRecord,
)
from src.research.analysis.registry_disposition_domain import (
    RegistryDisposition,
    RelationshipType,
)
from src.research.provenance.canonical import compute_research_run_id


VALIDATED = "atr_regime=high__session=London"
NONVALIDATED = "atr_regime=high"
SECOND_PATTERN = "atr_regime=high__weekday=Monday"


def _sha(character: str) -> str:
    return "sha256:" + character * 64


def _validated(
    candidate: str = VALIDATED,
) -> ValidatedCandidateAuthorityRecord:
    return ValidatedCandidateAuthorityRecord(
        candidate_identity=candidate,
        validation_authority_identity=_sha("a"),
        validation_record_identity=_sha("b"),
        provenance_identity=_sha("c"),
    )


def _group(
    *,
    members: tuple[str, ...] = (VALIDATED,),
    identity: str = _sha("d"),
) -> CandidateMaskEquivalenceGroup:
    ordered = tuple(sorted(members))
    return CandidateMaskEquivalenceGroup(
        group_identity_sha256=identity,
        scientific_universe_identity_sha256=_sha("e"),
        member_candidates=ordered,
        relationship_edge_identities=(
            () if len(ordered) == 1 else (_sha("f"),)
        ),
    )


def _members(
    group: CandidateMaskEquivalenceGroup,
) -> tuple[CandidateMaskEquivalenceMember, ...]:
    return tuple(
        CandidateMaskEquivalenceMember(
            group_identity_sha256=group.group_identity_sha256,
            candidate=candidate,
            member_ordinal=ordinal,
        )
        for ordinal, candidate in enumerate(group.member_candidates)
    )


def _assignment(
    group: CandidateMaskEquivalenceGroup,
    *,
    representative: str | None = None,
) -> CandidateRepresentativeAssignment:
    selected = representative or group.member_candidates[0]
    return CandidateRepresentativeAssignment(
        assignment_identity_sha256=_sha("1"),
        group_identity_sha256=group.group_identity_sha256,
        representative_identity_sha256=_sha("2"),
        representative_candidate=selected,
        member_candidates=group.member_candidates,
        selection_rule="fewest_predicates_then_lexicographic",
        tie_break_reason=(
            "singleton"
            if len(group.member_candidates) == 1
            else "fewest_predicates"
        ),
    )


def _parent_row(
    *,
    row_identity: str | None = None,
    child: str = VALIDATED,
) -> ParentLineageAuthorityRecord:
    values = {
        "child_candidate": child,
        "child_depth": 2,
        "removed_property_name": "session",
        "removed_property_value": "London",
        "parent_candidate": NONVALIDATED,
        "parent_depth": 1,
        "child_source_run_id": _sha("3"),
        "contract_version": "1",
        "canonicalization_version": "1",
    }
    expected = compute_research_run_id(values)
    return ParentLineageAuthorityRecord(
        source_record_identity=row_identity or expected,
        authority_identity=_sha("4"),
        **values,
    )


def _lineage_row(
    *,
    lineage_id: str = "LINEAGE_000001",
    status: str = "matched",
    pattern: str | None = "session=London",
    cluster: str | None = "cluster-1",
) -> PatternClusterLineageAuthorityRecord:
    return PatternClusterLineageAuthorityRecord(
        source_record_identity=compute_research_run_id(
            {
                "lineage_id": lineage_id,
                "candidate_identity": VALIDATED,
                "membership_status": status,
                "pattern_identity": pattern,
                "cluster_identity": cluster,
            }
        ),
        authority_identity=_sha("5"),
        lineage_id=lineage_id,
        candidate_identity=VALIDATED,
        membership_status=status,
        pattern_identity=pattern,
        cluster_identity=cluster,
    )


def _build(
    *,
    validated_records: tuple[
        ValidatedCandidateAuthorityRecord, ...
    ] = (),
    groups: tuple[CandidateMaskEquivalenceGroup, ...] = (),
    members: tuple[CandidateMaskEquivalenceMember, ...] = (),
    assignments: tuple[CandidateRepresentativeAssignment, ...] = (),
    parent_rows: tuple[ParentLineageAuthorityRecord, ...] = (),
    lineage_rows: tuple[
        PatternClusterLineageAuthorityRecord, ...
    ] = (),
):
    if not groups:
        singleton = _group()
        groups = (singleton,)
        members = _members(singleton)
        assignments = (_assignment(singleton),)
    return RegistryDispositionBuilder().build(
        validated_records=validated_records or (_validated(),),
        equivalence_authority_identity=_sha("6"),
        equivalence_groups=groups,
        equivalence_members=members,
        representative_authority_identity=_sha("7"),
        representative_policy_identity=_sha("8"),
        representative_assignments=assignments,
        disposition_authority_identity=_sha("9"),
        parent_authority_identity=_sha("4"),
        lineage_authority_identity=_sha("5"),
        parent_rows=parent_rows,
        lineage_rows=lineage_rows,
    )


def test_builds_validated_singleton_registry() -> None:
    registry = _build()

    assert tuple(
        member.candidate_identity
        for member in registry.authoritative_members
    ) == (VALIDATED,)
    assert tuple(
        record.disposition for record in registry.disposition_records
    ) == (RegistryDisposition.AUTHORITATIVE_VALIDATED_MEMBER,)
    assert not registry.exact_mask_equivalence_relationships
    assert len(registry.equivalence_representative_relationships) == 1


def test_projects_nonvalidated_exact_equivalent_without_promotion() -> None:
    group = _group(members=(VALIDATED, NONVALIDATED))
    registry = _build(
        groups=(group,),
        members=_members(group),
        assignments=(_assignment(group, representative=NONVALIDATED),),
    )

    assert len(registry.authoritative_members) == 1
    assert registry.authoritative_members[0].candidate_identity == VALIDATED
    assert {
        record.candidate_identity: record.disposition
        for record in registry.disposition_records
    } == {
        VALIDATED: RegistryDisposition.AUTHORITATIVE_VALIDATED_MEMBER,
        NONVALIDATED: RegistryDisposition.NON_MEMBER,
    }
    exact = registry.exact_mask_equivalence_relationships[0]
    assert exact.subject_candidate_identity == VALIDATED
    assert exact.object_identity == NONVALIDATED
    assert len(exact.evidence_binding.evidence_references) == 3


def test_projects_self_and_nonself_representatives() -> None:
    singleton = _build()
    assert (
        singleton.equivalence_representative_relationships[0]
        .object_identity
        == VALIDATED
    )

    group = _group(members=(VALIDATED, NONVALIDATED))
    nonself = _build(
        groups=(group,),
        members=_members(group),
        assignments=(_assignment(group, representative=NONVALIDATED),),
    )
    relationship = nonself.equivalence_representative_relationships[0]
    assert relationship.object_identity == NONVALIDATED
    assert len(relationship.evidence_binding.evidence_references) == 1


def test_projects_immediate_parent_with_complete_row_witness() -> None:
    registry = _build(parent_rows=(_parent_row(),))

    relationship = registry.parent_lineage_relationships[0]
    assert relationship.relationship_type is RelationshipType.PARENT_LINEAGE
    reference = relationship.evidence_binding.evidence_references[0]
    assert reference.evidence_object_key == (
        VALIDATED,
        "2",
        "session",
        "London",
        NONVALIDATED,
        "1",
        _sha("3"),
        "1",
        "1",
    )


def test_projects_matched_patterns_and_excludes_unmatched_lineage() -> None:
    registry = _build(
        lineage_rows=(
            _lineage_row(),
            _lineage_row(
                lineage_id="LINEAGE_000002",
                status="no_canonical_pattern",
                pattern=None,
                cluster=None,
            ),
        )
    )

    assert len(registry.pattern_membership_relationships) == 1
    assert len(registry.cluster_membership_relationships) == 1


def test_preserves_multiple_patterns_and_collapses_cluster_witnesses() -> None:
    registry = _build(
        lineage_rows=(
            _lineage_row(),
            _lineage_row(
                lineage_id="LINEAGE_000002",
                pattern=SECOND_PATTERN,
            ),
        )
    )

    assert len(registry.pattern_membership_relationships) == 2
    assert len(registry.cluster_membership_relationships) == 1
    assert len(
        registry.cluster_membership_relationships[
            0
        ].evidence_binding.evidence_references
    ) == 2


def test_build_is_input_order_independent_and_repeatable() -> None:
    rows = (
        _lineage_row(),
        _lineage_row(
            lineage_id="LINEAGE_000002",
            pattern=SECOND_PATTERN,
        ),
    )

    assert _build(lineage_rows=rows) == _build(
        lineage_rows=tuple(reversed(rows))
    )


def test_rejects_duplicate_validation_identity() -> None:
    with pytest.raises(ValueError, match="duplicate validation"):
        _build(validated_records=(_validated(), _validated()))


def test_rejects_inconsistent_equivalence_membership() -> None:
    first = _group(identity=_sha("d"))
    second = _group(identity=_sha("e"))

    with pytest.raises(ValueError, match="multiple groups"):
        _build(
            groups=(first, second),
            members=_members(first) + _members(second),
            assignments=(_assignment(first), _assignment(second)),
        )


def test_rejects_missing_or_invalid_representative_assignment() -> None:
    group = _group(members=(VALIDATED, NONVALIDATED))
    with pytest.raises(ValueError, match="missing representative"):
        _build(groups=(group,), members=_members(group), assignments=())

    assignment = _assignment(group, representative=NONVALIDATED)
    with pytest.raises(ValueError, match="representative"):
        _build(
            groups=(group,),
            members=_members(group),
            assignments=(
                replace(
                    assignment,
                    member_candidates=(NONVALIDATED, SECOND_PATTERN),
                ),
            ),
        )


def test_rejects_duplicate_parent_and_lineage_source_identity() -> None:
    parent = _parent_row()
    with pytest.raises(ValueError, match="duplicate parent"):
        _build(parent_rows=(parent, parent))

    lineage = _lineage_row()
    with pytest.raises(ValueError, match="duplicate lineage"):
        _build(lineage_rows=(lineage, lineage))


def test_rejects_duplicate_relationship_semantic_key() -> None:
    first = _parent_row()
    changed_payload = {
        **first.identity_payload(),
        "removed_property_name": "weekday",
        "removed_property_value": "Monday",
    }
    second = replace(
        first,
        source_record_identity=compute_research_run_id(
            changed_payload
        ),
        removed_property_name="weekday",
        removed_property_value="Monday",
    )

    with pytest.raises(
        ValueError,
        match="duplicate relationship semantic key",
    ):
        _build(parent_rows=(first, second))


def test_rejects_unresolved_required_equivalence_witness() -> None:
    group = _group(members=(VALIDATED, NONVALIDATED))

    with pytest.raises(
        ValueError,
        match="equivalence members",
    ):
        _build(
            groups=(group,),
            members=(_members(group)[0],),
            assignments=(
                _assignment(group, representative=NONVALIDATED),
            ),
        )


def test_rejects_conflicting_source_content_under_identity() -> None:
    lineage = _lineage_row()

    with pytest.raises(ValueError):
        replace(
            lineage,
            pattern_identity=SECOND_PATTERN,
        )


def test_rejects_noncanonical_candidate_and_authority_mismatch() -> None:
    with pytest.raises(ValueError, match="canonical candidate"):
        _build(validated_records=(_validated("session=London__atr_regime=high"),))

    with pytest.raises(ValueError, match="authority"):
        _build(
            lineage_rows=(
                replace(_lineage_row(), authority_identity=_sha("6")),
            )
        )
