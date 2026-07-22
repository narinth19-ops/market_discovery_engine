import pandas as pd

from src.research.candidate.generator import Candidate
from src.research.candidate.logical_mask_redundancy_pruner import (
    LogicalMaskRedundancyPruner,
)


def _mask(values: list[bool]) -> pd.Series:
    return pd.Series(
        values,
        index=pd.RangeIndex(len(values)),
        dtype=bool,
    )


def test_prune_removes_child_when_direct_parent_mask_is_identical() -> None:
    parent = Candidate(
        name="pdl_distance_bucket=below",
        filters={
            "pdl_distance_bucket": "below",
        },
    )
    child = Candidate(
        name=(
            "pdl_distance_bucket=below"
            "__pdh_distance_bucket=below"
        ),
        filters={
            "pdl_distance_bucket": "below",
            "pdh_distance_bucket": "below",
        },
    )

    candidates = [parent, child]
    masks = {
        parent.name: _mask(
            [True, False, True, False]
        ),
        child.name: _mask(
            [True, False, True, False]
        ),
    }

    result = LogicalMaskRedundancyPruner().prune(
        candidates=candidates,
        masks=masks,
    )

    assert result == [parent]


def test_prune_keeps_child_when_child_mask_is_strict_subset() -> None:
    parent = Candidate(
        name="atr_regime=high",
        filters={
            "atr_regime": "high",
        },
    )
    child = Candidate(
        name=(
            "atr_regime=high"
            "__breakout_strength_bucket=Q3"
        ),
        filters={
            "atr_regime": "high",
            "breakout_strength_bucket": "Q3",
        },
    )

    candidates = [parent, child]
    masks = {
        parent.name: _mask(
            [True, True, True, False]
        ),
        child.name: _mask(
            [True, False, True, False]
        ),
    }

    result = LogicalMaskRedundancyPruner().prune(
        candidates=candidates,
        masks=masks,
    )

    assert result == candidates


def test_prune_keeps_candidates_without_parent_child_relationship() -> None:
    session = Candidate(
        name="session=London",
        filters={
            "session": "London",
        },
    )
    weekday = Candidate(
        name="weekday=Monday",
        filters={
            "weekday": "Monday",
        },
    )

    candidates = [session, weekday]
    masks = {
        session.name: _mask(
            [True, False, True, False]
        ),
        weekday.name: _mask(
            [True, False, True, False]
        ),
    }

    result = LogicalMaskRedundancyPruner().prune(
        candidates=candidates,
        masks=masks,
    )

    assert result == candidates


def test_prune_removes_child_when_any_direct_parent_mask_is_identical() -> None:
    parent_pdl = Candidate(
        name="pdl_distance_bucket=near",
        filters={
            "pdl_distance_bucket": "near",
        },
    )
    parent_breakout = Candidate(
        name="breakout_strength_bucket=Q3",
        filters={
            "breakout_strength_bucket": "Q3",
        },
    )
    child = Candidate(
        name=(
            "pdl_distance_bucket=near"
            "__breakout_strength_bucket=Q3"
        ),
        filters={
            "pdl_distance_bucket": "near",
            "breakout_strength_bucket": "Q3",
        },
    )

    candidates = [
        parent_pdl,
        parent_breakout,
        child,
    ]
    masks = {
        parent_pdl.name: _mask(
            [True, False, True, False]
        ),
        parent_breakout.name: _mask(
            [True, True, False, False]
        ),
        child.name: _mask(
            [True, False, True, False]
        ),
    }

    result = LogicalMaskRedundancyPruner().prune(
        candidates=candidates,
        masks=masks,
    )

    assert result == [
        parent_pdl,
        parent_breakout,
    ]


def test_prune_compares_only_direct_parents() -> None:
    root = Candidate(
        name="atr_regime=high",
        filters={
            "atr_regime": "high",
        },
    )
    intermediate = Candidate(
        name=(
            "atr_regime=high"
            "__session=London"
        ),
        filters={
            "atr_regime": "high",
            "session": "London",
        },
    )
    child = Candidate(
        name=(
            "atr_regime=high"
            "__session=London"
            "__breakout_strength_bucket=Q3"
        ),
        filters={
            "atr_regime": "high",
            "session": "London",
            "breakout_strength_bucket": "Q3",
        },
    )

    candidates = [
        root,
        intermediate,
        child,
    ]
    masks = {
        root.name: _mask(
            [True, True, True, False]
        ),
        intermediate.name: _mask(
            [True, False, True, False]
        ),
        child.name: _mask(
            [True, True, True, False]
        ),
    }

    result = LogicalMaskRedundancyPruner().prune(
        candidates=candidates,
        masks=masks,
    )

    assert result == candidates


def test_prune_raises_when_candidate_mask_is_missing() -> None:
    candidate = Candidate(
        name="atr_regime=high",
        filters={
            "atr_regime": "high",
        },
    )

    try:
        LogicalMaskRedundancyPruner().prune(
            candidates=[candidate],
            masks={},
        )
    except KeyError as exc:
        assert candidate.name in str(exc)
    else:
        raise AssertionError(
            "Expected missing candidate mask to raise KeyError"
        )
