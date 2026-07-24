from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_expansion_dominance_report as runner


def test_run_generates_expansion_dominance_report(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "expansion_canonical_audit.csv"
    )

    output_path = (
        tmp_path
        / "expansion_dominance_report.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                "parent__child",
            ],
            "base_candidate": [
                "parent",
            ],
            "return_gain": [
                0.02,
            ],
            "incremental_edge_score": [
                0.03,
            ],
            "expansion_stability_score": [
                0.9,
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
