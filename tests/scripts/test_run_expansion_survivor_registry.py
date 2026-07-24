from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_expansion_survivor_registry as runner


def test_run_generates_expansion_survivor_registry(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "expansion_dominance_report.csv"
    )

    output_path = (
        tmp_path
        / "expansion_survivor_registry.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                "child",
                "removed",
            ],
            "base_candidate": [
                "parent",
                "parent",
            ],
            "return_gain": [
                0.02,
                -0.01,
            ],
            "incremental_edge_score": [
                0.03,
                -0.02,
            ],
            "expansion_stability_score": [
                0.9,
                0.5,
            ],
            "classification": [
                "canonical_child",
                "dominated_by_sibling",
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

    assert result.loc[
        0,
        "candidate",
    ] == "child"
