from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_refinement_expansion_frontier as runner


def test_run_generates_refinement_expansion_frontier(
    tmp_path: Path,
) -> None:
    registry_path = (
        tmp_path
        / "refinement_property_registry.csv"
    )

    dominance_path = (
        tmp_path
        / "refinement_property_dominance_audit.csv"
    )

    output_path = (
        tmp_path
        / "refinement_expansion_frontier.csv"
    )

    pd.DataFrame(
        {
            "property": [
                "parkinson_volatility_regime",
                "pdl_distance_bucket",
            ],
            "property_value": [
                "high",
                "above",
            ],
        }
    ).to_csv(
        registry_path,
        index=False,
    )

    pd.DataFrame(
        {
            "property_a": [
                "parkinson_volatility_regime",
            ],
            "property_value_a": [
                "high",
            ],
            "property_b": [
                "pdl_distance_bucket",
            ],
            "property_value_b": [
                "above",
            ],
            "classification": [
                "dominates",
            ],
        }
    ).to_csv(
        dominance_path,
        index=False,
    )

    result = runner.run(
        registry_path=registry_path,
        dominance_path=dominance_path,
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
    assert result.loc[0, "relationship"] == (
        "validated_refinement"
    )
