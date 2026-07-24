from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_refinement_family_robustness as runner


def test_run_generates_refinement_family_robustness(
    tmp_path: Path,
) -> None:
    hierarchy_path = (
        tmp_path
        / "refinement_family_hierarchy.csv"
    )

    walk_path = (
        tmp_path
        / "candidate_expansion_walk_forward.csv"
    )

    output_path = (
        tmp_path
        / "refinement_family_robustness.csv"
    )

    pd.DataFrame(
        {
            "family_id": ["FAMILY_0001"],
            "child_pattern": ["pattern_a"],
            "added_dimension": ["x"],
            "added_value": ["1"],
        }
    ).to_csv(
        hierarchy_path,
        index=False,
    )

    pd.DataFrame(
        {
            "candidate": ["pattern_a"],
            "test_year": [2020],
            "count": [100],
            "mean_r": [0.1],
            "profit_factor": [1.2],
        }
    ).to_csv(
        walk_path,
        index=False,
    )

    result = runner.run(
        hierarchy_path=hierarchy_path,
        walk_forward_path=walk_path,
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
    assert result.loc[0, "years_tested"] == 1
