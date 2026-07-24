from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_canonical_property_attribution as runner


def test_run_generates_canonical_property_attribution(
    tmp_path: Path,
) -> None:

    feature_path = (
        tmp_path
        / "feature_contribution_report.csv"
    )

    ablation_path = (
        tmp_path
        / "core_edge_ablation_summary.csv"
    )

    interaction_path = (
        tmp_path
        / "validated_edge_interaction_contribution.csv"
    )

    triple_interaction_path = (
        tmp_path
        / "validated_edge_triple_interaction_contribution.csv"
    )

    output_path = (
        tmp_path
        / "canonical_property_attribution.csv"
    )

    pd.DataFrame(
        {
            "feature_family": [
                "breakout_strength_bucket",
            ],
            "feature_value": [
                "Q3",
            ],
            "mean_r": [
                0.03,
            ],
            "mean_stability_score": [
                0.9,
            ],
            "classification": [
                "alpha",
            ],
        }
    ).to_csv(
        feature_path,
        index=False,
    )

    pd.DataFrame(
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
    ).to_csv(
        ablation_path,
        index=False,
    )

    pd.DataFrame(
        {
            "feature_a": [
                "breakout_strength_bucket=Q3",
            ],
            "feature_b": [
                "parkinson_volatility_regime=high",
            ],
            "significant_ratio": [
                0.92,
            ],
        }
    ).to_csv(
        interaction_path,
        index=False,
    )

    pd.DataFrame(
        {
            "feature_a": [
                "breakout_strength_bucket=Q3",
            ],
            "feature_b": [
                "parkinson_volatility_regime=high",
            ],
            "feature_c": [
                "pdh_distance_bucket=below",
            ],
            "significant_ratio": [
                0.93,
            ],
        }
    ).to_csv(
        triple_interaction_path,
        index=False,
    )

    result = runner.run(
        feature_path=feature_path,
        ablation_path=ablation_path,
        interaction_path=interaction_path,
        triple_interaction_path=triple_interaction_path,
        output_path=output_path,
    )

    assert output_path.exists()

    written = pd.read_csv(
        output_path
    )

    pd.testing.assert_frame_equal(
        result,
        written,
        check_dtype=False,
    )

    assert len(result) == 1
    assert result.loc[
        0,
        "canonical_role",
    ] == "PRIMARY_EDGE"
