from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_validated_refinement_registry as runner


def test_run_generates_validated_refinement_registry(
    tmp_path: Path,
) -> None:
    hierarchy_path = (
        tmp_path
        / "expansion_hierarchy_audit.csv"
    )

    output_path = (
        tmp_path
        / "validated_refinement_registry.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                (
                    "atr_regime=high"
                    "__parkinson_volatility_regime=high"
                ),
                (
                    "atr_regime=high"
                    "__session=Asia"
                ),
            ],
            "base_candidate": [
                "atr_regime=high",
                "atr_regime=high",
            ],
            "return_gain": [
                0.01,
                -0.01,
            ],
            "incremental_edge_score": [
                0.02,
                -0.02,
            ],
            "expansion_stability_score": [
                0.9,
                0.8,
            ],
            "hierarchy_classification": [
                "surviving_refinement",
                "redundant_child",
            ],
        }
    ).to_csv(
        hierarchy_path,
        index=False,
    )

    result = runner.run(
        hierarchy_path=hierarchy_path,
        output_path=output_path,
    )

    assert output_path.exists()

    assert len(result) == 1

    assert (
        result.loc[
            0,
            "candidate",
        ]
        ==
        (
            "atr_regime=high"
            "__parkinson_volatility_regime=high"
        )
    )

    assert (
        result.loc[
            0,
            "hierarchy_classification",
        ]
        ==
        "surviving_refinement"
    )
