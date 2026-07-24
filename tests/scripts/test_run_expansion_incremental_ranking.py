from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_expansion_incremental_ranking as runner


def test_run_generates_expansion_incremental_ranking(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "expansion_incremental_audit.csv"
    )

    output_path = (
        tmp_path
        / "expansion_incremental_ranking.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                "child",
            ],
            "incremental_classification": [
                "strong_incremental_edge",
            ],
            "incremental_edge_score": [
                0.10,
            ],
            "expansion_stability_score": [
                0.90,
            ],
            "expansion_count": [
                1000,
            ],
            "sample_ratio": [
                0.80,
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
