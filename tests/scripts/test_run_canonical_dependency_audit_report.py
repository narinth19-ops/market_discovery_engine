from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_canonical_dependency_audit_report as runner


def test_run_generates_canonical_dependency_audit_report(
    tmp_path: Path,
) -> None:

    dependency_path = (
        tmp_path
        / "canonical_property_dependency_map.csv"
    )

    properties_path = (
        tmp_path
        / "cluster_property_consolidation.csv"
    )

    output_path = (
        tmp_path
        / "canonical_dependency_audit_report.csv"
    )

    pd.DataFrame(
        {
            "property_a": [
                "breakout_strength_bucket",
            ],
            "property_value_a": [
                "Q3",
            ],
            "property_b": [
                "parkinson_volatility_regime",
            ],
            "property_value_b": [
                "high",
            ],
            "relationship": [
                "STRUCTURAL_COMBINATION",
            ],
            "interaction_ratio": [
                0.527273,
            ],
            "mean_robustness": [
                61.232688,
            ],
        }
    ).to_csv(
        dependency_path,
        index=False,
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
            "cluster_count": [
                6,
                4,
            ],
            "family_count": [
                13,
                8,
            ],
            "mean_yearly_r": [
                0.03,
                0.04,
            ],
            "mean_positive_year_ratio": [
                0.86,
                0.93,
            ],
            "mean_profit_factor": [
                1.06,
                1.09,
            ],
        }
    ).to_csv(
        properties_path,
        index=False,
    )

    result = runner.run(
        dependency_path=dependency_path,
        properties_path=properties_path,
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
        "classification",
    ] == "CORE_COMBINATION"
