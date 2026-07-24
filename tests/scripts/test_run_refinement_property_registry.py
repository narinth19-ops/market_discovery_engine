from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_refinement_property_registry as runner


def test_run_generates_refinement_property_registry(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "refinement_family_robustness_ranking.csv"
    )

    output_path = (
        tmp_path
        / "refinement_property_registry.csv"
    )

    pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
            ],
            "added_dimension": [
                "parkinson_volatility_regime",
            ],
            "added_value": [
                "high",
            ],
            "family_score": [
                0.5,
            ],
            "mean_yearly_r": [
                0.05,
            ],
            "positive_year_ratio": [
                1.0,
            ],
            "mean_profit_factor": [
                1.1,
            ],
            "worst_year_r": [
                -0.01,
            ],
        }
    ).to_csv(
        input_path,
        index=False,
    )

    result = runner.run(
        input_path=input_path,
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
    assert result.loc[0, "property"] == (
        "parkinson_volatility_regime"
    )
