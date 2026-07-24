from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_expansion_dominance_summary as runner


def test_run_generates_expansion_dominance_summary(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "expansion_dominance_report.csv"
    )

    output_path = (
        tmp_path
        / "expansion_dominance_summary.csv"
    )

    pd.DataFrame(
        {
            "classification": [
                "canonical_child",
                "dominated_by_sibling",
            ],
            "incremental_edge_score": [
                0.05,
                -0.01,
            ],
            "expansion_stability_score": [
                0.9,
                0.7,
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
        "total_candidates",
    ] == 2
