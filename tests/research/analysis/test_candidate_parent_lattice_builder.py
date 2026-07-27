import pytest

from src.research.analysis.candidate_parent_lattice_builder import (
    CandidateParentLatticeBuilder,
)


def test_build_parent_lattice_preserves_edges_and_deduplicates_parents(
) -> None:
    builder = CandidateParentLatticeBuilder(
        base_filters={"atr_regime": "high"},
        expected_child_depth=4,
    )

    lattice = builder.build(
        [
            (
                "weekday=Monday"
                "__session=London"
                "__atr_regime=high"
                "__pdh_distance_bucket=near"
                "__breakout_strength_bucket=Q1"
            ),
            (
                "pdh_distance_bucket=near"
                "__weekday=Tuesday"
                "__breakout_strength_bucket=Q1"
                "__atr_regime=high"
                "__session=London"
            ),
        ]
    )

    assert lattice.child_count == 2
    assert lattice.edge_count == 8
    assert lattice.unique_parent_count == 7

    assert tuple(
        edge.child_candidate
        for edge in lattice.edges
    ) == tuple(
        sorted(
            edge.child_candidate
            for edge in lattice.edges
        )
    )
    assert all(
        edge.child_candidate.startswith(
            "atr_regime=high"
        )
        for edge in lattice.edges
    )
    assert all(
        "atr_regime=high"
        in edge.parent_candidate
        for edge in lattice.edges
    )
    assert all(
        edge.child_depth == 4
        and edge.parent_depth == 3
        for edge in lattice.edges
    )
    assert len(
        {
            (
                edge.child_candidate,
                edge.removed_property_name,
                edge.parent_candidate,
            )
            for edge in lattice.edges
        }
    ) == 8
    assert tuple(
        parent.parent_candidate
        for parent in lattice.parents
    ) == tuple(
        sorted(
            parent.parent_candidate
            for parent in lattice.parents
        )
    )

    shared_parent = (
        "atr_regime=high"
        "__breakout_strength_bucket=Q1"
        "__pdh_distance_bucket=near"
        "__session=London"
    )
    parent = next(
        parent
        for parent in lattice.parents
        if parent.parent_candidate == shared_parent
    )
    assert parent.source_edge_count == 2


def test_build_parent_lattice_is_order_invariant() -> None:
    builder = CandidateParentLatticeBuilder(
        base_filters={"atr_regime": "high"},
        expected_child_depth=4,
    )
    candidates = [
        (
            "weekday=Monday"
            "__session=London"
            "__atr_regime=high"
            "__pdh_distance_bucket=near"
            "__breakout_strength_bucket=Q1"
        ),
        (
            "weekday=Tuesday"
            "__session=London"
            "__atr_regime=high"
            "__pdh_distance_bucket=near"
            "__breakout_strength_bucket=Q1"
        ),
    ]

    assert builder.build(candidates) == builder.build(
        reversed(candidates)
    )


@pytest.mark.parametrize(
    ("candidate", "message"),
    [
        ("not-a-candidate", "Invalid candidate"),
        (
            (
                "atr_regime=high"
                "__a=1__b=2__c=3__d=value=ambiguous"
            ),
            "reserved delimiter",
        ),
        (
            "atr_regime=high__a=1__b=2__c=3",
            "unexpected non-base depth",
        ),
        (
            "atr_regime=low__a=1__b=2__c=3__d=4",
            "does not preserve base filter",
        ),
    ],
)
def test_build_parent_lattice_fails_closed_on_invalid_identity(
    candidate: str,
    message: str,
) -> None:
    builder = CandidateParentLatticeBuilder(
        base_filters={"atr_regime": "high"},
        expected_child_depth=4,
    )

    with pytest.raises(ValueError, match=message):
        builder.build([candidate])


def test_build_parent_lattice_rejects_equivalent_duplicate_children(
) -> None:
    builder = CandidateParentLatticeBuilder(
        base_filters={"atr_regime": "high"},
        expected_child_depth=4,
    )

    with pytest.raises(
        ValueError,
        match="Duplicate canonical child candidate",
    ):
        builder.build(
            [
                (
                    "atr_regime=high"
                    "__a=1__b=2__c=3__d=4"
                ),
                (
                    "d=4__c=3__b=2__a=1"
                    "__atr_regime=high"
                ),
            ]
        )


def test_build_parent_lattice_rejects_typed_base_filter_mismatch(
) -> None:
    with pytest.raises(
        ValueError,
        match="JSON-compatible string values",
    ):
        CandidateParentLatticeBuilder(
            base_filters={  # type: ignore[dict-item]
                "base": 1
            },
            expected_child_depth=1,
        )
