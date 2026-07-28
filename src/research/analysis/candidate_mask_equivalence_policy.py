from __future__ import annotations

from collections.abc import Iterable

from src.research.analysis.candidate_mask_equivalence_domain import (
    CandidateMaskEquivalenceGroup,
    CandidateRepresentativeAssignment,
)
from src.research.candidate.canonical import canonical_candidate_name
from src.research.candidate.parser import CandidateParser
from src.research.provenance.canonical import compute_research_run_id


SELECTION_RULE = "fewest_predicates_then_lexicographic"


class CandidateMaskEquivalencePolicy:
    """Assign deterministic representatives to completed groups."""

    def __init__(self) -> None:
        self._parser = CandidateParser()

    def assign(
        self,
        groups: Iterable[CandidateMaskEquivalenceGroup],
    ) -> tuple[CandidateRepresentativeAssignment, ...]:
        ordered_groups = tuple(
            sorted(
                groups,
                key=lambda group: group.group_identity_sha256,
            )
        )
        seen_group_identities: set[str] = set()
        seen_candidates: set[str] = set()
        assignments: list[CandidateRepresentativeAssignment] = []

        for group in ordered_groups:
            if not isinstance(group, CandidateMaskEquivalenceGroup):
                raise ValueError("equivalence group has invalid type")
            if group.group_identity_sha256 in seen_group_identities:
                raise ValueError("duplicate equivalence group identity")
            seen_group_identities.add(group.group_identity_sha256)

            predicate_counts = self._validate_members(
                group.member_candidates
            )
            overlap = seen_candidates.intersection(
                group.member_candidates
            )
            if overlap:
                raise ValueError(
                    "duplicate candidate identity across groups"
                )
            seen_candidates.update(group.member_candidates)

            minimum_count = min(predicate_counts.values())
            winners = tuple(
                sorted(
                    candidate
                    for candidate, count in predicate_counts.items()
                    if count == minimum_count
                )
            )
            if not winners:
                raise ValueError("representative selection has no winner")
            representative = winners[0]
            if representative not in group.member_candidates:
                raise ValueError(
                    "representative is not contained in group"
                )

            if len(group.member_candidates) == 1:
                tie_break_reason = "singleton"
            elif len(winners) == 1:
                tie_break_reason = "fewest_predicates"
            else:
                tie_break_reason = "lexicographic_tie_break"

            representative_identity = compute_research_run_id(
                {
                    "contract_version": 1,
                    "group_identity_sha256": group.group_identity_sha256,
                    "representative_candidate": representative,
                    "predicate_count": minimum_count,
                    "selection_rule": SELECTION_RULE,
                }
            )
            assignment_identity = compute_research_run_id(
                {
                    "contract_version": 1,
                    "group_identity_sha256": group.group_identity_sha256,
                    "representative_identity_sha256": (
                        representative_identity
                    ),
                    "representative_candidate": representative,
                    "member_candidates": list(group.member_candidates),
                    "selection_rule": SELECTION_RULE,
                    "tie_break_reason": tie_break_reason,
                }
            )
            assignments.append(
                CandidateRepresentativeAssignment(
                    assignment_identity_sha256=assignment_identity,
                    group_identity_sha256=group.group_identity_sha256,
                    representative_identity_sha256=(
                        representative_identity
                    ),
                    representative_candidate=representative,
                    member_candidates=group.member_candidates,
                    selection_rule=SELECTION_RULE,
                    tie_break_reason=tie_break_reason,
                )
            )

        return tuple(assignments)

    def _validate_members(
        self,
        candidates: tuple[str, ...],
    ) -> dict[str, int]:
        if not candidates:
            raise ValueError("equivalence group must not be empty")
        if len(set(candidates)) != len(candidates):
            raise ValueError(
                "equivalence group contains duplicate candidate identity"
            )

        predicate_counts: dict[str, int] = {}
        for candidate in candidates:
            try:
                predicates = self._parser.parse(candidate)
            except (TypeError, ValueError) as error:
                raise ValueError(
                    f"invalid canonical candidate: {candidate!r}"
                ) from error
            if canonical_candidate_name(predicates) != candidate:
                raise ValueError(
                    f"invalid canonical candidate: {candidate!r}"
                )
            predicate_counts[candidate] = len(predicates)
        return predicate_counts
