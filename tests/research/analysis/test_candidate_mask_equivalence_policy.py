from __future__ import annotations

import pytest

from src.research.analysis.candidate_mask_equivalence_domain import (
    CandidateMaskEquivalenceGroup,
)
from src.research.analysis.candidate_mask_equivalence_policy import (
    CandidateMaskEquivalencePolicy,
)


def _sha(character: str) -> str:
    return f"sha256:{character * 64}"


def _group(
    members: tuple[str, ...],
    *,
    identity: str = "1",
) -> CandidateMaskEquivalenceGroup:
    return CandidateMaskEquivalenceGroup(
        group_identity_sha256=_sha(identity),
        scientific_universe_identity_sha256=_sha("9"),
        member_candidates=members,
        relationship_edge_identities=(
            () if len(members) == 1 else (_sha("8"),)
        ),
    )


def test_assigns_singleton_representative() -> None:
    group = _group(("session=London",))

    assignment = CandidateMaskEquivalencePolicy().assign((group,))[0]

    assert assignment.group_identity_sha256 == group.group_identity_sha256
    assert assignment.representative_candidate == "session=London"
    assert assignment.member_candidates == group.member_candidates
    assert assignment.selection_rule == (
        "fewest_predicates_then_lexicographic"
    )
    assert assignment.tie_break_reason == "singleton"


def test_assigns_fewest_predicate_in_two_member_group() -> None:
    group = _group(
        (
            "session=London",
            "session=London__weekday=Monday",
        )
    )

    assignment = CandidateMaskEquivalencePolicy().assign((group,))[0]

    assert assignment.representative_candidate == "session=London"
    assert assignment.tie_break_reason == "fewest_predicates"


def test_assigns_fewest_predicate_in_three_member_group() -> None:
    group = _group(
        (
            "breakout_bucket=0__session=London",
            "session=London",
            "session=London__weekday=Monday",
        )
    )

    assignment = CandidateMaskEquivalencePolicy().assign((group,))[0]

    assert assignment.representative_candidate == "session=London"
    assert assignment.tie_break_reason == "fewest_predicates"


def test_uses_lexicographic_tie_break() -> None:
    group = _group(
        (
            "session=London",
            "weekday=Monday",
        )
    )

    assignment = CandidateMaskEquivalencePolicy().assign((group,))[0]

    assert assignment.representative_candidate == "session=London"
    assert assignment.tie_break_reason == "lexicographic_tie_break"


def test_assignment_is_repeatable_and_does_not_modify_group() -> None:
    group = _group(
        (
            "session=London",
            "weekday=Monday",
        )
    )
    policy = CandidateMaskEquivalencePolicy()

    first = policy.assign((group,))
    second = policy.assign((group,))

    assert first == second
    assert group.member_candidates == (
        "session=London",
        "weekday=Monday",
    )


def test_assignment_is_group_input_order_independent() -> None:
    group_a = _group(("session=London",), identity="1")
    group_b = _group(("weekday=Monday",), identity="2")
    policy = CandidateMaskEquivalencePolicy()

    assert policy.assign((group_a, group_b)) == policy.assign(
        (group_b, group_a)
    )


def test_representative_always_belongs_to_group() -> None:
    groups = (
        _group(("session=London",), identity="1"),
        _group(
            (
                "session=London__weekday=Monday",
                "weekday=Monday",
            ),
            identity="2",
        ),
    )

    assignments = CandidateMaskEquivalencePolicy().assign(groups)

    assert all(
        assignment.representative_candidate
        in assignment.member_candidates
        for assignment in assignments
    )


def test_rejects_empty_group() -> None:
    group = _group(("session=London",))
    object.__setattr__(group, "member_candidates", ())

    with pytest.raises(ValueError, match="must not be empty"):
        CandidateMaskEquivalencePolicy().assign((group,))


def test_rejects_duplicate_candidate_identity() -> None:
    group = _group(("session=London",))
    object.__setattr__(
        group,
        "member_candidates",
        ("session=London", "session=London"),
    )

    with pytest.raises(ValueError, match="duplicate candidate"):
        CandidateMaskEquivalencePolicy().assign((group,))


def test_rejects_malformed_canonical_candidate() -> None:
    group = _group(("session=London",))
    object.__setattr__(
        group,
        "member_candidates",
        ("weekday=Monday__session=London",),
    )

    with pytest.raises(ValueError, match="canonical candidate"):
        CandidateMaskEquivalencePolicy().assign((group,))


def test_rejects_candidate_appearing_in_multiple_groups() -> None:
    group_a = _group(("session=London",), identity="1")
    group_b = _group(("session=London",), identity="2")

    with pytest.raises(ValueError, match="duplicate candidate"):
        CandidateMaskEquivalencePolicy().assign((group_a, group_b))
