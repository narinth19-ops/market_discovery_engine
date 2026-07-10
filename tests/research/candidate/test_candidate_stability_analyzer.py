from __future__ import annotations

import pandas as pd
import pytest

from src.research.candidate.stability_analyzer import (
    CandidateStabilityAnalyzer,
)


CANDIDATE_COLUMNS = (
    "session",
    "weekday",
    "atr_regime",
)


def make_analyzer(
    *,
    expected_fold_count: int | None = None,
    minimum_reliable_sample_count: int = 100,
) -> CandidateStabilityAnalyzer:
    return CandidateStabilityAnalyzer(
        candidate_columns=CANDIDATE_COLUMNS,
        fold_column="fold",
        outcome_column="mean_outcome",
        sample_count_column="sample_count",
        expected_fold_count=expected_fold_count,
        minimum_reliable_sample_count=minimum_reliable_sample_count,
    )


def test_analyze_stable_candidate() -> None:
    data = pd.DataFrame(
        {
            "session": ["London"] * 4,
            "weekday": ["Monday"] * 4,
            "atr_regime": ["high"] * 4,
            "fold": [1, 2, 3, 4],
            "mean_outcome": [0.20, 0.10, 0.30, 0.15],
            "sample_count": [150, 140, 160, 130],
        }
    )

    result = make_analyzer(
        expected_fold_count=4,
    ).analyze(data)

    assert len(result) == 1

    row = result.iloc[0]

    assert row["fold_count"] == 4
    assert row["positive_fold_count"] == 4
    assert row["positive_fold_ratio"] == pytest.approx(1.0)
    assert row["fold_coverage_ratio"] == pytest.approx(1.0)
    assert row["sign_consistency"] == pytest.approx(1.0)
    assert row["sample_reliability"] == pytest.approx(1.0)
    assert row["stability_score"] == pytest.approx(1.0)
    assert row["mean_outcome"] == pytest.approx(0.1875)
    assert row["median_outcome"] == pytest.approx(0.175)
    assert row["min_fold_outcome"] == pytest.approx(0.10)
    assert row["max_fold_outcome"] == pytest.approx(0.30)
    assert row["worst_fold_outcome"] == pytest.approx(0.10)
    assert row["mean_sample_count"] == pytest.approx(145.0)
    assert row["min_sample_count"] == 130


def test_analyze_unstable_candidate() -> None:
    data = pd.DataFrame(
        {
            "session": ["NewYork"] * 4,
            "weekday": ["Tuesday"] * 4,
            "atr_regime": ["mid"] * 4,
            "fold": [1, 2, 3, 4],
            "mean_outcome": [0.20, -0.10, 0.15, -0.25],
            "sample_count": [120, 120, 120, 120],
        }
    )

    result = make_analyzer(
        expected_fold_count=4,
    ).analyze(data)

    row = result.iloc[0]

    assert row["positive_fold_count"] == 2
    assert row["positive_fold_ratio"] == pytest.approx(0.5)
    assert row["sign_consistency"] == pytest.approx(0.0)
    assert row["stability_score"] == pytest.approx(0.5)


def test_analyze_penalizes_missing_folds() -> None:
    data = pd.DataFrame(
        {
            "session": ["Asia"] * 3,
            "weekday": ["Friday"] * 3,
            "atr_regime": ["low"] * 3,
            "fold": [1, 2, 3],
            "mean_outcome": [0.10, 0.12, 0.08],
            "sample_count": [100, 100, 100],
        }
    )

    result = make_analyzer(
        expected_fold_count=5,
    ).analyze(data)

    row = result.iloc[0]

    assert row["fold_count"] == 3
    assert row["positive_fold_ratio"] == pytest.approx(1.0)
    assert row["fold_coverage_ratio"] == pytest.approx(0.6)
    assert row["stability_score"] == pytest.approx(0.6)


def test_analyze_penalizes_low_sample_count() -> None:
    data = pd.DataFrame(
        {
            "session": ["London"] * 3,
            "weekday": ["Wednesday"] * 3,
            "atr_regime": ["high"] * 3,
            "fold": [1, 2, 3],
            "mean_outcome": [0.10, 0.20, 0.15],
            "sample_count": [40, 80, 60],
        }
    )

    result = make_analyzer(
        expected_fold_count=3,
        minimum_reliable_sample_count=100,
    ).analyze(data)

    row = result.iloc[0]

    assert row["min_sample_count"] == 40
    assert row["sample_reliability"] == pytest.approx(0.4)
    assert row["stability_score"] == pytest.approx(0.4)


def test_analyze_returns_empty_result_for_empty_input() -> None:
    data = pd.DataFrame(
        columns=[
            *CANDIDATE_COLUMNS,
            "fold",
            "mean_outcome",
            "sample_count",
        ]
    )

    result = make_analyzer().analyze(data)

    assert result.empty
    assert list(result.columns) == [
        *CANDIDATE_COLUMNS,
        "fold_count",
        "positive_fold_count",
        "positive_fold_ratio",
        "mean_outcome",
        "median_outcome",
        "outcome_std",
        "min_fold_outcome",
        "max_fold_outcome",
        "worst_fold_outcome",
        "mean_sample_count",
        "min_sample_count",
        "fold_coverage_ratio",
        "sign_consistency",
        "sample_reliability",
        "stability_score",
    ]


def test_analyze_rejects_missing_columns() -> None:
    data = pd.DataFrame(
        {
            "session": ["London"],
            "weekday": ["Monday"],
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        make_analyzer().analyze(data)


def test_analyze_rejects_duplicate_candidate_fold_rows() -> None:
    data = pd.DataFrame(
        {
            "session": ["London", "London"],
            "weekday": ["Monday", "Monday"],
            "atr_regime": ["high", "high"],
            "fold": [1, 1],
            "mean_outcome": [0.10, 0.20],
            "sample_count": [100, 100],
        }
    )

    with pytest.raises(
        ValueError,
        match="Duplicate candidate-fold rows",
    ):
        make_analyzer().analyze(data)


def test_analyze_does_not_mutate_input() -> None:
    data = pd.DataFrame(
        {
            "session": ["London", "London"],
            "weekday": ["Monday", "Monday"],
            "atr_regime": ["high", "high"],
            "fold": [1, 2],
            "mean_outcome": [0.10, 0.20],
            "sample_count": [100, 100],
        }
    )

    original = data.copy(deep=True)

    make_analyzer(
        expected_fold_count=2,
    ).analyze(data)

    pd.testing.assert_frame_equal(
        data,
        original,
    )


def test_analyze_preserves_scalar_single_candidate_key() -> None:
    data = pd.DataFrame(
        {
            "candidate": [
                "session=London__atr_regime=high",
                "session=London__atr_regime=high",
            ],
            "fold": [2021, 2022],
            "mean_outcome": [0.10, 0.20],
            "sample_count": [100, 100],
        }
    )

    analyzer = CandidateStabilityAnalyzer(
        candidate_columns=("candidate",),
        fold_column="fold",
        outcome_column="mean_outcome",
        sample_count_column="sample_count",
        expected_fold_count=2,
        minimum_reliable_sample_count=100,
    )

    result = analyzer.analyze(data)

    assert result.loc[0, "candidate"] == (
        "session=London__atr_regime=high"
    )
    assert isinstance(
        result.loc[0, "candidate"],
        str,
    )
