from __future__ import annotations

import pandas as pd
import pytest

from src.research.reporting.feature_contribution_report import (
    FeatureContributionReportBuilder,
)


def _stability_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__breakout_strength_bucket=Q3",
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                ),
                "atr_regime=high__breakout_strength_bucket=Q4",
                "atr_regime=high__range_compression_regime=normal",
            ],
            "stability_score": [
                0.70,
                0.90,
                0.85,
                0.40,
            ],
        }
    )


def _survival_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__breakout_strength_bucket=Q3",
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                ),
                "atr_regime=high__breakout_strength_bucket=Q4",
                "atr_regime=high__range_compression_regime=normal",
            ],
            "years": [
                11,
                11,
                11,
                11,
            ],
            "mean_r": [
                0.020,
                0.035,
                0.040,
                -0.005,
            ],
            "avg_profit_factor": [
                1.04,
                1.08,
                1.09,
                0.99,
            ],
            "robustness_score": [
                11.44,
                11.88,
                11.99,
                10.89,
            ],
        }
    )


def _validated_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__breakout_strength_bucket=Q3",
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                ),
                "atr_regime=high__breakout_strength_bucket=Q4",
                "atr_regime=high__range_compression_regime=normal",
            ],
            "effect_size": [
                0.01,
                0.04,
                0.05,
                -0.01,
            ],
            "is_significant": [
                False,
                True,
                True,
                False,
            ],
        }
    )


def test_build_expands_candidate_tokens_into_feature_values() -> None:
    report = FeatureContributionReportBuilder(
        minimum_candidate_count=1,
    ).build(
        stability=_stability_frame(),
        survival=_survival_frame(),
        validated=_validated_frame(),
    )

    q3 = report[
        (
            report["feature_family"]
            == "breakout_strength_bucket"
        )
        & (
            report["feature_value"]
            == "Q3"
        )
    ].iloc[0]

    assert q3["candidate_count"] == 2
    assert q3["validated_count"] == 1
    assert q3["validated_ratio"] == pytest.approx(0.5)
    assert q3["mean_effect_size"] == pytest.approx(0.025)
    assert q3["mean_profit_factor"] == pytest.approx(1.06)
    assert q3["mean_r"] == pytest.approx(0.0275)
    assert q3["mean_stability_score"] == pytest.approx(0.80)


def test_build_calculates_dominance_against_validated_universe() -> None:
    report = FeatureContributionReportBuilder(
        minimum_candidate_count=1,
    ).build(
        stability=_stability_frame(),
        survival=_survival_frame(),
        validated=_validated_frame(),
    )

    atr_high = report[
        (
            report["feature_family"]
            == "atr_regime"
        )
        & (
            report["feature_value"]
            == "high"
        )
    ].iloc[0]

    q4 = report[
        (
            report["feature_family"]
            == "breakout_strength_bucket"
        )
        & (
            report["feature_value"]
            == "Q4"
        )
    ].iloc[0]

    assert atr_high["validated_count"] == 2
    assert atr_high["dominance_score"] == pytest.approx(1.0)

    assert q4["validated_count"] == 1
    assert q4["dominance_score"] == pytest.approx(0.5)


def test_build_classifies_alpha_feature() -> None:
    report = FeatureContributionReportBuilder(
        minimum_candidate_count=1,
        alpha_validated_ratio=0.50,
        alpha_effect_size=0.03,
        stability_threshold=0.75,
    ).build(
        stability=_stability_frame(),
        survival=_survival_frame(),
        validated=_validated_frame(),
    )

    parkinson_high = report[
        (
            report["feature_family"]
            == "parkinson_volatility_regime"
        )
        & (
            report["feature_value"]
            == "high"
        )
    ].iloc[0]

    assert parkinson_high["classification"] == "alpha"


def test_build_classifies_stability_feature() -> None:
    report = FeatureContributionReportBuilder(
        minimum_candidate_count=1,
        alpha_validated_ratio=0.75,
        alpha_effect_size=0.10,
        stability_threshold=0.75,
    ).build(
        stability=_stability_frame(),
        survival=_survival_frame(),
        validated=_validated_frame(),
    )

    q4 = report[
        (
            report["feature_family"]
            == "breakout_strength_bucket"
        )
        & (
            report["feature_value"]
            == "Q4"
        )
    ].iloc[0]

    assert q4["classification"] == "stability"


def test_build_classifies_noise_feature() -> None:
    report = FeatureContributionReportBuilder(
        minimum_candidate_count=1,
        alpha_validated_ratio=0.50,
        alpha_effect_size=0.03,
        stability_threshold=0.75,
    ).build(
        stability=_stability_frame(),
        survival=_survival_frame(),
        validated=_validated_frame(),
    )

    normal = report[
        (
            report["feature_family"]
            == "range_compression_regime"
        )
        & (
            report["feature_value"]
            == "normal"
        )
    ].iloc[0]

    assert normal["classification"] == "noise"


def test_build_classifies_sparse_before_other_classes() -> None:
    report = FeatureContributionReportBuilder(
        minimum_candidate_count=2,
        alpha_validated_ratio=0.50,
        alpha_effect_size=0.03,
        stability_threshold=0.75,
    ).build(
        stability=_stability_frame(),
        survival=_survival_frame(),
        validated=_validated_frame(),
    )

    parkinson_high = report[
        (
            report["feature_family"]
            == "parkinson_volatility_regime"
        )
        & (
            report["feature_value"]
            == "high"
        )
    ].iloc[0]

    assert parkinson_high["candidate_count"] == 1
    assert parkinson_high["classification"] == "sparse"


def test_build_accepts_string_significance_values() -> None:
    validated = _validated_frame()

    validated["is_significant"] = [
        "False",
        "True",
        "true",
        "FALSE",
    ]

    report = FeatureContributionReportBuilder(
        minimum_candidate_count=1,
    ).build(
        stability=_stability_frame(),
        survival=_survival_frame(),
        validated=validated,
    )

    atr_high = report[
        (
            report["feature_family"]
            == "atr_regime"
        )
        & (
            report["feature_value"]
            == "high"
        )
    ].iloc[0]

    assert atr_high["validated_count"] == 2


def test_build_rejects_candidate_universe_mismatch() -> None:
    survival = _survival_frame().iloc[:-1].copy()

    with pytest.raises(
        ValueError,
        match="candidate universe",
    ):
        FeatureContributionReportBuilder().build(
            stability=_stability_frame(),
            survival=survival,
            validated=_validated_frame(),
        )


def test_build_rejects_malformed_candidate_token() -> None:
    stability = _stability_frame().copy()
    survival = _survival_frame().copy()
    validated = _validated_frame().copy()

    malformed = "atr_regime=high__malformed"

    stability.loc[0, "candidate"] = malformed
    survival.loc[0, "candidate"] = malformed
    validated.loc[0, "candidate"] = malformed

    with pytest.raises(
        ValueError,
        match="Malformed candidate token",
    ):
        FeatureContributionReportBuilder().build(
            stability=stability,
            survival=survival,
            validated=validated,
        )


def test_build_returns_declared_output_columns() -> None:
    result = FeatureContributionReportBuilder(
        minimum_candidate_count=1,
    ).build(
        stability=_stability_frame(),
        survival=_survival_frame(),
        validated=_validated_frame(),
    )

    assert result.columns.tolist() == [
        "feature_family",
        "feature_value",
        "candidate_count",
        "validated_count",
        "validated_ratio",
        "validated_ratio_percentile",
        "mean_effect_size",
        "effect_size_percentile",
        "mean_profit_factor",
        "mean_r",
        "mean_stability_score",
        "stability_percentile",
        "mean_robustness_score",
        "dominance_score",
        "classification",
    ]


def test_classification_uses_relative_feature_evidence_without_requiring_unreachable_absolute_thresholds() -> None:
    stability = pd.DataFrame(
        {
            "candidate": [
                "feature_a=strong",
                "feature_b=middle",
                "feature_c=weak",
                "feature_d=noise",
            ],
            "stability_score": [
                0.61,
                0.50,
                0.40,
                0.05,
            ],
        }
    )

    survival = pd.DataFrame(
        {
            "candidate": [
                "feature_a=strong",
                "feature_b=middle",
                "feature_c=weak",
                "feature_d=noise",
            ],
            "mean_r": [
                0.03,
                0.02,
                0.01,
                -0.01,
            ],
            "avg_profit_factor": [
                1.08,
                1.05,
                1.02,
                0.98,
            ],
            "robustness_score": [
                100.0,
                70.0,
                40.0,
                5.0,
            ],
        }
    )

    validated = pd.DataFrame(
        {
            "candidate": [
                "feature_a=strong",
                "feature_b=middle",
                "feature_c=weak",
                "feature_d=noise",
            ],
            "effect_size": [
                0.025,
                0.018,
                0.010,
                -0.010,
            ],
            "is_significant": [
                True,
                True,
                False,
                False,
            ],
        }
    )

    report = FeatureContributionReportBuilder(
        minimum_candidate_count=1,
    ).build(
        stability=stability,
        survival=survival,
        validated=validated,
    )

    classifications = dict(
        zip(
            report["feature_value"],
            report["classification"],
            strict=True,
        )
    )

    assert classifications["strong"] == "relative_alpha"
    assert classifications["noise"] == "noise"


def test_build_assigns_zero_effect_percentile_when_effect_evidence_is_missing() -> None:
    stability = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "session=NewYork",
            ],
            "stability_score": [
                0.40,
                0.50,
            ],
        }
    )

    survival = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "session=NewYork",
            ],
            "mean_r": [
                -0.01,
                -0.02,
            ],
            "avg_profit_factor": [
                0.99,
                0.98,
            ],
            "robustness_score": [
                5.0,
                4.0,
            ],
        }
    )

    validated = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "session=NewYork",
            ],
            "effect_size": [
                float("nan"),
                float("nan"),
            ],
            "is_significant": [
                False,
                False,
            ],
        }
    )

    report = FeatureContributionReportBuilder(
        minimum_candidate_count=1,
    ).build(
        stability=stability,
        survival=survival,
        validated=validated,
    )

    assert (
        report["effect_size_percentile"]
        .eq(0.0)
        .all()
    )
    assert (
        report["effect_size_percentile"]
        .notna()
        .all()
    )
    assert set(report["classification"]) == {
        "noise"
    }
