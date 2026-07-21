import pandas as pd
import pytest

from src.research.reporting.validated_edge_registry_builder import (
    ValidatedEdgeRegistryBuilder,
)


def _ranking() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": (
                    "pdl_distance_bucket=above"
                    "__atr_regime=high"
                ),
                "years_tested": 10,
                "total_trades": 1000,
                "mean_profit_factor": 1.08,
                "median_profit_factor": 1.07,
                "mean_r": 0.04,
                "profitable_years": 9,
                "consistency": 0.9,
                "robustness_score": 100.0,
            },
            {
                "candidate": (
                    "breakout_strength_bucket=Q4"
                    "__atr_regime=high"
                ),
                "years_tested": 10,
                "total_trades": 2000,
                "mean_profit_factor": 1.10,
                "median_profit_factor": 1.09,
                "mean_r": 0.05,
                "profitable_years": 10,
                "consistency": 1.0,
                "robustness_score": 200.0,
            },
        ]
    )


def _validation() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": (
                    "atr_regime=high"
                    "__pdl_distance_bucket=above"
                ),
                "sample_size": 1100,
                "mean_return": 0.04,
                "effect_size": 0.03,
                "statistical_power": 1.0,
                "p_value": 0.0001,
                "adjusted_p_value": 0.001,
                "is_significant": True,
            },
            {
                "candidate": (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                ),
                "sample_size": 2200,
                "mean_return": 0.05,
                "effect_size": 0.04,
                "statistical_power": 1.0,
                "p_value": 0.00001,
                "adjusted_p_value": 0.0001,
                "is_significant": True,
            },
        ]
    )


def _forward() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": (
                    "pdl_distance_bucket=above"
                    "__atr_regime=high"
                ),
                "count": 100,
                "mean_r": 0.03,
                "median_r": 0.02,
                "win_rate": 0.52,
                "profit_factor": 1.06,
                "test_year": 2026,
            },
            {
                "candidate": (
                    "breakout_strength_bucket=Q4"
                    "__atr_regime=high"
                ),
                "count": 200,
                "mean_r": 0.04,
                "median_r": 0.03,
                "win_rate": 0.53,
                "profit_factor": 1.08,
                "test_year": 2026,
            },
        ]
    )


def _stability() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": (
                    "atr_regime=high"
                    "__pdl_distance_bucket=above"
                ),
                "fold_count": 11,
                "positive_fold_count": 10,
                "positive_fold_ratio": 10 / 11,
                "mean_outcome": 0.03,
                "median_outcome": 0.03,
                "outcome_std": 0.01,
                "worst_fold_outcome": -0.001,
                "fold_coverage_ratio": 11 / 12,
                "stability_score": 10 / 12,
            },
            {
                "candidate": (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                ),
                "fold_count": 11,
                "positive_fold_count": 11,
                "positive_fold_ratio": 1.0,
                "mean_outcome": 0.04,
                "median_outcome": 0.04,
                "outcome_std": 0.01,
                "worst_fold_outcome": 0.01,
                "fold_coverage_ratio": 11 / 12,
                "stability_score": 11 / 12,
            },
        ]
    )


def _survival() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "candidate": (
                    "pdl_distance_bucket=above"
                    "__atr_regime=high"
                ),
                "years": 11,
                "rows": 11,
                "mean_r": 0.03,
                "mean_r_std": 0.01,
                "avg_profit_factor": 1.06,
                "min_profit_factor": 0.99,
                "robustness_score": 11.0,
            },
            {
                "candidate": (
                    "breakout_strength_bucket=Q4"
                    "__atr_regime=high"
                ),
                "years": 11,
                "rows": 11,
                "mean_r": 0.04,
                "mean_r_std": 0.01,
                "avg_profit_factor": 1.08,
                "min_profit_factor": 1.01,
                "robustness_score": 12.0,
            },
        ]
    )


def _build() -> pd.DataFrame:
    return ValidatedEdgeRegistryBuilder().build(
        ranking=_ranking(),
        validation=_validation(),
        forward=_forward(),
        stability=_stability(),
        survival=_survival(),
    )


def test_registry_builder_canonicalizes_candidate() -> None:
    result = _build()

    assert result["candidate"].tolist() == [
        (
            "atr_regime=high"
            "__breakout_strength_bucket=Q4"
        ),
        (
            "atr_regime=high"
            "__pdl_distance_bucket=above"
        ),
    ]


def test_registry_builder_generates_deterministic_edge_ids() -> None:
    result = _build()

    assert result["edge_id"].tolist() == [
        "EDGE_001",
        "EDGE_002",
    ]


def test_registry_builder_outputs_schema_without_family() -> None:
    result = _build()

    assert "family" not in result.columns

    assert result.columns.tolist() == [
        "edge_id",
        "candidate",
        "historical_years",
        "historical_positive_years",
        "historical_positive_ratio",
        "historical_mean_r",
        "historical_median_profit_factor",
        "historical_mean_profit_factor",
        "historical_sample_size",
        "forward_year",
        "forward_sample_size",
        "forward_mean_r",
        "forward_median_r",
        "forward_profit_factor",
        "forward_win_rate",
        "effect_size",
        "adjusted_p_value",
        "positive_fold_ratio",
        "worst_fold_outcome",
        "stability_score",
        "survival_years",
        "survival_mean_r",
        "survival_mean_r_std",
        "survival_avg_profit_factor",
        "survival_min_profit_factor",
        "survival_robustness_score",
    ]


def test_registry_builder_merges_required_metrics() -> None:
    result = _build()

    row = result.loc[
        result["candidate"].eq(
            "atr_regime=high"
            "__breakout_strength_bucket=Q4"
        )
    ].iloc[0]

    assert row["historical_years"] == 10
    assert row["historical_positive_years"] == 10
    assert row["historical_positive_ratio"] == 1.0
    assert row["historical_mean_r"] == 0.05
    assert row["historical_sample_size"] == 2000

    assert row["forward_year"] == 2026
    assert row["forward_sample_size"] == 200
    assert row["forward_mean_r"] == 0.04
    assert row["forward_profit_factor"] == 1.08

    assert row["effect_size"] == 0.04
    assert row["adjusted_p_value"] == 0.0001

    assert row["positive_fold_ratio"] == 1.0
    assert row["worst_fold_outcome"] == 0.01
    assert row["stability_score"] == 11 / 12

    assert row["survival_years"] == 11
    assert row["survival_avg_profit_factor"] == 1.08
    assert row["survival_min_profit_factor"] == 1.01


def test_registry_builder_rejects_duplicate_canonical_candidate() -> None:
    ranking = _ranking()

    duplicate = ranking.iloc[[0]].copy()
    duplicate.loc[
        :,
        "candidate",
    ] = (
        "atr_regime=high"
        "__pdl_distance_bucket=above"
    )

    ranking = pd.concat(
        [
            ranking,
            duplicate,
        ],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError,
        match="Duplicate canonical candidate in ranking",
    ):
        ValidatedEdgeRegistryBuilder().build(
            ranking=ranking,
            validation=_validation(),
            forward=_forward(),
            stability=_stability(),
            survival=_survival(),
        )


def test_registry_builder_requires_matching_candidate_sets() -> None:
    forward = _forward().iloc[[0]].copy()

    with pytest.raises(
        ValueError,
        match="Candidate set mismatch",
    ):
        ValidatedEdgeRegistryBuilder().build(
            ranking=_ranking(),
            validation=_validation(),
            forward=forward,
            stability=_stability(),
            survival=_survival(),
        )


def test_registry_builder_rejects_missing_required_column() -> None:
    validation = _validation().drop(
        columns=["adjusted_p_value"]
    )

    with pytest.raises(
        ValueError,
        match=(
            "validation missing required columns: "
            "adjusted_p_value"
        ),
    ):
        ValidatedEdgeRegistryBuilder().build(
            ranking=_ranking(),
            validation=validation,
            forward=_forward(),
            stability=_stability(),
            survival=_survival(),
        )
