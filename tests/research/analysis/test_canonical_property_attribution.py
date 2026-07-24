from __future__ import annotations

import pandas as pd

from src.research.analysis.canonical_property_attribution import (
    CanonicalPropertyAttribution,
)


def test_assign_primary_edge_role_from_ablation() -> None:
    feature = pd.DataFrame(
        {
            "feature_family": [
                "breakout_strength_bucket",
            ],
            "feature_value": [
                "Q3",
            ],
            "classification": [
                "alpha",
            ],
            "mean_r": [
                0.03,
            ],
            "mean_stability_score": [
                0.9,
            ],
        }
    )

    ablation = pd.DataFrame(
        {
            "removed_feature": [
                "breakout_strength_bucket=Q3",
            ],
            "contribution_rank": [
                1,
            ],
            "contribution_score": [
                0.0067,
            ],
        }
    )

    result = CanonicalPropertyAttribution().build(
        feature_contribution=feature,
        ablation=ablation,
    )

    row = result.iloc[0]

    assert row["canonical_role"] == (
        "PRIMARY_EDGE"
    )


def test_assign_amplifier_role_from_interaction() -> None:
    feature = pd.DataFrame(
        {
            "feature_family": [
                "parkinson_volatility_regime",
            ],
            "feature_value": [
                "high",
            ],
            "classification": [
                "alpha",
            ],
            "mean_r": [
                0.02,
            ],
            "mean_stability_score": [
                0.9,
            ],
        }
    )

    ablation = pd.DataFrame(
        {
            "removed_feature": [
                "parkinson_volatility_regime=high",
            ],
            "contribution_rank": [
                2,
            ],
            "contribution_score": [
                0.0019,
            ],
        }
    )

    interaction = pd.DataFrame(
        {
            "feature_a": [
                "breakout_strength_bucket=Q3",
            ],
            "feature_b": [
                "parkinson_volatility_regime=high",
            ],
            "significant_ratio": [
                0.928,
            ],
            "mean_robustness": [
                124.0,
            ],
        }
    )

    result = CanonicalPropertyAttribution().build(
        feature_contribution=feature,
        ablation=ablation,
        interaction=interaction,
    )

    row = result.iloc[0]

    assert row["canonical_role"] == (
        "AMPLIFIER"
    )


def test_assign_location_filter_role_from_location_evidence() -> None:
    feature = pd.DataFrame(
        {
            "feature_family": [
                "pdh_distance_bucket",
            ],
            "feature_value": [
                "below",
            ],
            "classification": [
                "relative_alpha",
            ],
            "mean_r": [
                0.02,
            ],
            "mean_stability_score": [
                0.85,
            ],
        }
    )

    ablation = pd.DataFrame(
        {
            "removed_feature": [
                "pdh_distance_bucket=below",
            ],
            "contribution_rank": [
                3,
            ],
            "contribution_score": [
                0.0002,
            ],
        }
    )

    interaction = pd.DataFrame(
        {
            "feature_a": [
                "pdh_distance_bucket=below",
            ],
            "feature_b": [
                "pdl_distance_bucket=above",
            ],
            "significant_ratio": [
                0.93,
            ],
            "mean_robustness": [
                187.0,
            ],
        }
    )

    result = CanonicalPropertyAttribution().build(
        feature_contribution=feature,
        ablation=ablation,
        interaction=interaction,
    )

    row = result.iloc[0]

    assert row["canonical_role"] == (
        "LOCATION_FILTER"
    )


def test_assign_context_role_for_secondary_properties() -> None:
    feature = pd.DataFrame(
        {
            "feature_family": [
                "session",
            ],
            "feature_value": [
                "Asia",
            ],
            "classification": [
                "relative_alpha",
            ],
            "mean_r": [
                0.02,
            ],
            "mean_stability_score": [
                0.85,
            ],
        }
    )

    ablation = pd.DataFrame(
        {
            "removed_feature": [
                "session=Asia",
            ],
            "contribution_rank": [
                5,
            ],
            "contribution_score": [
                0.001,
            ],
        }
    )

    interaction = pd.DataFrame(
        {
            "feature_a": [
                "session=Asia",
            ],
            "feature_b": [
                "parkinson_volatility_regime=high",
            ],
            "significant_ratio": [
                0.85,
            ],
            "mean_robustness": [
                90.0,
            ],
        }
    )

    result = CanonicalPropertyAttribution().build(
        feature_contribution=feature,
        ablation=ablation,
        interaction=interaction,
    )

    row = result.iloc[0]

    assert row["canonical_role"] == (
        "CONTEXT"
    )


def test_build_evidence_score_and_reason() -> None:
    feature = pd.DataFrame(
        {
            "feature_family": [
                "breakout_strength_bucket",
            ],
            "feature_value": [
                "Q3",
            ],
            "classification": [
                "alpha",
            ],
            "mean_r": [
                0.03,
            ],
            "mean_stability_score": [
                0.9,
            ],
        }
    )

    ablation = pd.DataFrame(
        {
            "removed_feature": [
                "breakout_strength_bucket=Q3",
            ],
            "contribution_rank": [
                1,
            ],
            "contribution_score": [
                0.0067,
            ],
        }
    )

    result = CanonicalPropertyAttribution().build(
        feature_contribution=feature,
        ablation=ablation,
    )

    row = result.iloc[0]

    assert row["evidence_score"] > 0
    assert isinstance(
        row["reason"],
        str,
    )


def test_assign_amplifier_role_from_triple_interaction() -> None:
    feature = pd.DataFrame(
        {
            "feature_family": [
                "parkinson_volatility_regime",
            ],
            "feature_value": [
                "high",
            ],
            "classification": [
                "alpha",
            ],
            "mean_r": [
                0.02,
            ],
            "mean_stability_score": [
                0.9,
            ],
        }
    )

    ablation = pd.DataFrame(
        {
            "removed_feature": [
                "parkinson_volatility_regime=high",
            ],
            "contribution_rank": [
                2,
            ],
            "contribution_score": [
                0.001,
            ],
        }
    )

    triple_interaction = pd.DataFrame(
        {
            "feature_a": [
                "parkinson_volatility_regime=high",
            ],
            "feature_b": [
                "pdh_distance_bucket=below",
            ],
            "feature_c": [
                "pdl_distance_bucket=above",
            ],
            "significant_ratio": [
                0.93,
            ],
        }
    )

    result = CanonicalPropertyAttribution().build(
        feature_contribution=feature,
        ablation=ablation,
        triple_interaction=triple_interaction,
    )

    row = result.iloc[0]

    assert row["canonical_role"] == (
        "AMPLIFIER"
    )


def test_evidence_score_without_ablation_is_finite() -> None:
    feature = pd.DataFrame(
        {
            "feature_family": [
                "session",
            ],
            "feature_value": [
                "Asia",
            ],
            "classification": [
                "relative_alpha",
            ],
            "mean_r": [
                0.02,
            ],
            "mean_stability_score": [
                0.85,
            ],
        }
    )

    ablation = pd.DataFrame(
        {
            "removed_feature": [],
            "contribution_rank": [],
            "contribution_score": [],
        }
    )

    result = CanonicalPropertyAttribution().build(
        feature_contribution=feature,
        ablation=ablation,
    )

    row = result.iloc[0]

    assert pd.notna(
        row["evidence_score"]
    )
