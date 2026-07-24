from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_expansion_incremental_audit as runner


def test_run_generates_expansion_incremental_audit(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "expansion_incremental_analysis.csv"
    )

    output_path = (
        tmp_path
        / "expansion_incremental_audit.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                "child",
            ],
            "base_candidate": [
                "parent",
            ],
            "added_dimension": [
                "session",
            ],
            "added_value": [
                "Asia",
            ],
            "return_gain": [
                0.02,
            ],
            "profit_factor_gain": [
                0.05,
            ],
            "incremental_edge_score": [
                0.07,
            ],
            "base_stability_score": [
                0.80,
            ],
            "expansion_stability_score": [
                0.90,
            ],
            "stability_gain": [
                0.10,
            ],
            "expansion_count": [
                1000,
            ],
            "base_count": [
                900,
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
