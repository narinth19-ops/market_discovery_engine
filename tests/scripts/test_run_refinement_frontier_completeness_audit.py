from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_refinement_frontier_completeness_audit as runner


def test_run_generates_refinement_frontier_completeness_audit(
    tmp_path: Path,
) -> None:
    hierarchy_path = (
        tmp_path
        / "refinement_family_hierarchy.csv"
    )

    frontier_path = (
        tmp_path
        / "refinement_expansion_frontier.csv"
    )

    output_path = (
        tmp_path
        / "refinement_frontier_completeness_audit.csv"
    )

    pd.DataFrame(
        {
            "family_id": [
                "FAMILY_0001",
                "FAMILY_0002",
            ],
            "child_pattern": [
                "pattern_a",
                "pattern_b",
            ],
        }
    ).to_csv(
        hierarchy_path,
        index=False,
    )

    pd.DataFrame(
        {
            "root_property": [
                "property_a",
            ],
            "root_value": [
                "high",
            ],
            "child_property": [
                "property_b",
            ],
            "child_value": [
                "above",
            ],
        }
    ).to_csv(
        frontier_path,
        index=False,
    )

    result = runner.run(
        hierarchy_path=hierarchy_path,
        frontier_path=frontier_path,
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

    assert result.loc[0, "coverage_ratio"] == 1.0
