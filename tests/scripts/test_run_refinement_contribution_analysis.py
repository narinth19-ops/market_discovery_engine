from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_refinement_contribution_analysis as runner


def test_run_generates_refinement_contribution_analysis(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "validated_refinement_registry.csv"
    )

    output_path = (
        tmp_path
        / "refinement_contribution_analysis.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                (
                    "atr_regime=high"
                    "__parkinson_volatility_regime=high"
                ),
            ],
            "base_candidate": [
                "atr_regime=high",
            ],
            "return_gain": [
                0.01,
            ],
            "incremental_edge_score": [
                0.02,
            ],
            "expansion_stability_score": [
                0.9,
            ],
            "hierarchy_classification": [
                "surviving_refinement",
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

    assert len(result) == 1

    assert {
        "added_dimension",
        "added_value",
        "mean_incremental_edge_score",
        "mean_stability_score",
    }.issubset(
        result.columns
    )

    assert (
        result.loc[
            0,
            "added_dimension",
        ]
        ==
        "parkinson_volatility_regime"
    )
