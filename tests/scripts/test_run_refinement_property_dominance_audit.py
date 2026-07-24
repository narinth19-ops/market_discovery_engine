from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_refinement_property_dominance_audit as runner


def test_run_generates_refinement_property_dominance_audit(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "refinement_property_registry.csv"
    )

    output_path = (
        tmp_path
        / "refinement_property_dominance_audit.csv"
    )

    pd.DataFrame(
        {
            "property": [
                "A",
                "B",
            ],
            "property_value": [
                "high",
                "high",
            ],
            "family_count": [
                5,
                3,
            ],
            "mean_family_score": [
                0.5,
                0.3,
            ],
            "max_family_score": [
                0.5,
                0.3,
            ],
            "min_family_score": [
                0.5,
                0.3,
            ],
            "mean_yearly_r": [
                0.05,
                0.03,
            ],
            "mean_positive_year_ratio": [
                1.0,
                0.8,
            ],
            "mean_profit_factor": [
                1.1,
                1.05,
            ],
            "worst_family_year_r": [
                -0.01,
                -0.05,
            ],
            "property_rank": [
                1,
                2,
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
    assert result.loc[0, "classification"] == (
        "dominates"
    )
