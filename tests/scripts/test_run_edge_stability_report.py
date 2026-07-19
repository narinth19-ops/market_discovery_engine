from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.run_edge_stability_report import (
    run,
)


def test_run_generates_edge_stability_report(
    tmp_path: Path,
):

    input_path = (
        tmp_path
        / "candidate_discovery_walk_forward.csv"
    )

    output_path = (
        tmp_path
        / "edge_stability.csv"
    )

    source = pd.DataFrame(
        {
            "candidate": [
                "EDGE_A",
                "EDGE_A",
                "EDGE_B",
                "EDGE_B",
            ],
            "test_year": [
                2021,
                2022,
                2021,
                2022,
            ],
            "mean_r": [
                0.10,
                0.20,
                0.10,
                -0.10,
            ],
            "count": [
                100,
                120,
                110,
                90,
            ],
        }
    )

    source.to_csv(
        input_path,
        index=False,
    )

    result = run(
        input_path=input_path,
        output_path=output_path,
    )

    assert output_path.exists()

    assert len(result) == 2

    assert (
        "stability_score"
        in result.columns
    )
