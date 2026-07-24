from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_refinement_family_overlap_audit as runner


def test_run_generates_refinement_family_overlap_audit(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "refinement_family_hierarchy.csv"
    )

    output_path = (
        tmp_path
        / "refinement_family_overlap_audit.csv"
    )

    pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0001",
                "FAMILY_0002",
                "FAMILY_0002",
            ],
            "child_pattern": [
                "a",
                "b",
                "b",
                "c",
            ],
            "added_dimension": [
                "x",
                "x",
                "y",
                "y",
            ],
            "added_value": [
                "1",
                "1",
                "2",
                "2",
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

    assert (
        result.loc[0, "shared_candidates"]
        == 1
    )
