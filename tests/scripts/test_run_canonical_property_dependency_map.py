from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_canonical_property_dependency_map as runner


def test_run_generates_canonical_property_dependency_map(
    tmp_path: Path,
) -> None:

    attribution_path = (
        tmp_path
        / "canonical_property_attribution.csv"
    )

    interaction_path = (
        tmp_path
        / "validated_edge_interaction_contribution.csv"
    )

    output_path = (
        tmp_path
        / "canonical_property_dependency_map.csv"
    )

    pd.DataFrame(
        {
            "property": [
                "breakout_strength_bucket",
                "parkinson_volatility_regime",
            ],
            "property_value": [
                "Q3",
                "high",
            ],
            "canonical_role": [
                "PRIMARY_EDGE",
                "AMPLIFIER",
            ],
        }
    ).to_csv(
        attribution_path,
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
                0.52,
            ],
            "mean_robustness": [
                61.0,
            ],
        }
    ).to_csv(
        interaction_path,
        index=False,
    )

    result = runner.run(
        attribution_path=attribution_path,
        interaction_path=interaction_path,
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
        "relationship",
    ] == "STRUCTURAL_COMBINATION"
