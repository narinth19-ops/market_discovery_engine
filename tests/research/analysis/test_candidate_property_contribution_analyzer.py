from dataclasses import fields

import numpy as np
import pandas as pd
import pytest

from src.research.analysis.candidate_parent_lattice_builder import (
    CandidateParentEdge,
)
from src.research.analysis.candidate_property_contribution_analyzer import (
    CandidatePropertyContributionAnalyzer,
    CandidatePropertyContributionResult,
)


def _edge() -> CandidateParentEdge:
    return CandidateParentEdge(
        child_candidate="child",
        child_depth=4,
        removed_property_name="session",
        removed_property_value="london",
        parent_candidate="parent",
        parent_depth=3,
    )


def _folds(
    deltas: list[float],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    years = list(range(2016, 2027))
    parent_values = [0.25] * 11
    child_values = [
        parent + delta
        for parent, delta in zip(
            parent_values,
            deltas,
            strict=True,
        )
    ]
    return (
        pd.DataFrame(
            {
                "candidate": ["child"] * 11,
                "test_year": years,
                "mean_r": child_values,
            }
        ),
        pd.DataFrame(
            {
                "parent_candidate": ["parent"] * 11,
                "test_year": years,
                "mean_r": parent_values,
            }
        ),
    )


def test_analyze_supported_edge_returns_mean_and_exact_p_value() -> None:
    child_folds, parent_folds = _folds(
        [1.0] * 11
    )

    result = CandidatePropertyContributionAnalyzer().analyze(
        edge=_edge(),
        child_folds=child_folds,
        parent_folds=parent_folds,
    )

    assert result.mean_delta == 1.0
    assert result.sign_flip_p_value == 2 / 2048


@pytest.mark.parametrize(
    ("deltas", "direction"),
    [
        ([1.0] * 11, "positive"),
        ([-1.0] * 11, "negative"),
        ([0.0] * 11, "zero"),
        (
            [
                -2.0,
                -1.0,
                0.0,
                0.0,
                1.0,
                1.0,
                1.0,
                1.0,
                1.0,
                1.0,
                1.0,
            ],
            "positive",
        ),
    ],
)
def test_analyze_reports_threshold_free_descriptive_evidence(
    deltas: list[float],
    direction: str,
) -> None:
    child_folds, parent_folds = _folds(deltas)

    result = CandidatePropertyContributionAnalyzer().analyze(
        edge=_edge(),
        child_folds=child_folds,
        parent_folds=parent_folds,
    )

    assert result.evidence_status == "Supported"
    assert result.unsupported_reason is None
    assert result.fold_count == 11
    assert result.mean_delta == pytest.approx(
        np.mean(deltas)
    )
    assert result.median_delta == pytest.approx(
        np.median(deltas)
    )
    assert result.std_delta == pytest.approx(
        np.std(deltas, ddof=0)
    )
    assert result.min_delta == pytest.approx(
        min(deltas)
    )
    assert result.max_delta == pytest.approx(
        max(deltas)
    )
    assert result.positive_fold_count == sum(
        delta > 0.0
        for delta in deltas
    )
    assert result.negative_fold_count == sum(
        delta < 0.0
        for delta in deltas
    )
    assert result.zero_fold_count == sum(
        delta == 0.0
        for delta in deltas
    )
    assert result.positive_fold_ratio == pytest.approx(
        result.positive_fold_count / 11
    )
    assert result.descriptive_direction == direction
    assert result.sign_flip_permutation_count == 2048
    assert result.bootstrap_ci_lower is not None
    assert result.bootstrap_ci_upper is not None
    assert len(result.folds) == 11


def test_analyze_is_deterministic_and_order_invariant() -> None:
    deltas = [
        -0.4,
        -0.2,
        -0.1,
        0.0,
        0.1,
        0.2,
        0.3,
        0.4,
        0.5,
        0.6,
        0.7,
    ]
    child_folds, parent_folds = _folds(deltas)
    analyzer = CandidatePropertyContributionAnalyzer()

    first = analyzer.analyze(
        edge=_edge(),
        child_folds=child_folds,
        parent_folds=parent_folds,
    )
    repeated = analyzer.analyze(
        edge=_edge(),
        child_folds=child_folds,
        parent_folds=parent_folds,
    )
    reordered = analyzer.analyze(
        edge=_edge(),
        child_folds=child_folds.sample(
            frac=1.0,
            random_state=7,
        ),
        parent_folds=parent_folds.sample(
            frac=1.0,
            random_state=11,
        ),
    )

    assert first == repeated == reordered


@pytest.mark.parametrize(
    ("mutation", "reason"),
    [
        ("missing_child", "incomplete_fold_evidence"),
        ("missing_parent", "incomplete_fold_evidence"),
        ("zero_trade_exclusion", "incomplete_fold_evidence"),
        ("nonfinite_child", "nonfinite_fold_evidence"),
        ("duplicate_parent", "duplicate_fold"),
    ],
)
def test_analyze_returns_unsupported_without_partial_statistics(
    mutation: str,
    reason: str,
) -> None:
    child_folds, parent_folds = _folds(
        [0.1] * 11
    )
    if mutation == "missing_child":
        child_folds = child_folds.iloc[:-1]
    elif mutation in {
        "missing_parent",
        "zero_trade_exclusion",
    }:
        parent_folds = parent_folds.iloc[:-1]
    elif mutation == "nonfinite_child":
        child_folds.loc[0, "mean_r"] = np.nan
    elif mutation == "duplicate_parent":
        parent_folds = pd.concat(
            [
                parent_folds,
                parent_folds.iloc[[0]],
            ],
            ignore_index=True,
        )

    result = CandidatePropertyContributionAnalyzer().analyze(
        edge=_edge(),
        child_folds=child_folds,
        parent_folds=parent_folds,
    )

    assert result.evidence_status == "Unsupported"
    assert result.unsupported_reason == reason
    assert result.child_candidate == "child"
    assert result.removed_property_name == "session"
    assert result.removed_property_value == "london"
    assert result.parent_candidate == "parent"
    assert result.folds == ()
    for field in fields(result):
        if field.name in {
            "child_candidate",
            "child_depth",
            "removed_property_name",
            "removed_property_value",
            "parent_candidate",
            "parent_depth",
            "evidence_status",
            "unsupported_reason",
            "folds",
        }:
            continue
        assert getattr(result, field.name) is None


def test_analyze_preserves_edge_identity_and_fold_alignment() -> None:
    child_folds, parent_folds = _folds(
        [float(value) for value in range(1, 12)]
    )
    child_folds = pd.concat(
        [
            child_folds,
            pd.DataFrame(
                {
                    "candidate": ["other"],
                    "test_year": [2016],
                    "mean_r": [999.0],
                }
            ),
        ],
        ignore_index=True,
    )

    result = CandidatePropertyContributionAnalyzer().analyze(
        edge=_edge(),
        child_folds=child_folds,
        parent_folds=parent_folds,
    )

    assert (
        result.child_candidate,
        result.child_depth,
        result.removed_property_name,
        result.removed_property_value,
        result.parent_candidate,
        result.parent_depth,
    ) == (
        "child",
        4,
        "session",
        "london",
        "parent",
        3,
    )
    assert [
        fold.test_year
        for fold in result.folds
    ] == list(range(2016, 2027))
    assert [
        fold.delta
        for fold in result.folds
    ] == pytest.approx(
        [float(value) for value in range(1, 12)]
    )


def test_analyze_result_schema_and_api_are_stable() -> None:
    child_folds, parent_folds = _folds(
        [0.1] * 11
    )

    result = CandidatePropertyContributionAnalyzer().analyze(
        edge=_edge(),
        child_folds=child_folds,
        parent_folds=parent_folds,
    )

    assert isinstance(
        result,
        CandidatePropertyContributionResult,
    )
    assert tuple(vars(result)) == (
        "child_candidate",
        "child_depth",
        "removed_property_name",
        "removed_property_value",
        "parent_candidate",
        "parent_depth",
        "evidence_status",
        "unsupported_reason",
        "fold_count",
        "mean_delta",
        "median_delta",
        "std_delta",
        "min_delta",
        "max_delta",
        "positive_fold_count",
        "negative_fold_count",
        "zero_fold_count",
        "positive_fold_ratio",
        "descriptive_direction",
        "sign_flip_p_value",
        "sign_flip_permutation_count",
        "bootstrap_ci_lower",
        "bootstrap_ci_upper",
        "folds",
    )
    with pytest.raises(
        AttributeError,
    ):
        result.mean_delta = 99.0  # type: ignore[misc]


def test_analyze_rejects_missing_input_schema() -> None:
    child_folds, parent_folds = _folds(
        [0.1] * 11
    )

    with pytest.raises(
        ValueError,
        match="child fold evidence is missing columns",
    ):
        CandidatePropertyContributionAnalyzer().analyze(
            edge=_edge(),
            child_folds=child_folds.drop(
                columns="mean_r"
            ),
            parent_folds=parent_folds,
        )
