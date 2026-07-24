from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_refinement_family_hierarchy as runner


def test_run_generates_refinement_family_hierarchy(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "validated_refinement_registry.csv"
    )

    output_path = (
        tmp_path
        / "refinement_family_hierarchy.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q3"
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

    assert {
        "family_id",
        "parent_pattern",
        "child_pattern",
        "added_dimension",
        "added_value",
        "hierarchy_depth",
    }.issubset(
        result.columns
    )

    assert len(result) == 1

    assert (
        result.loc[0, "added_dimension"]
        ==
        "breakout_strength_bucket"
    )

    assert (
        result.loc[0, "added_value"]
        ==
        "Q3"
    )
