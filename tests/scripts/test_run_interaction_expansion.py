from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.run_interaction_expansion import run


def test_run_writes_candidate_expansion_csv(
    tmp_path: Path,
) -> None:
    stability_path = tmp_path / "candidate_stability.csv"
    summary_path = tmp_path / "three_way_interaction_summary.csv"
    output_path = tmp_path / "candidate_expansion.csv"
    config_path = tmp_path / "candidate_discovery.yaml"

    candidate_stability = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "weekday=Monday",
                "atr_regime=high",
                "month=January",
                "month=February",
                (
                    "session=London__weekday=Monday"
                    "__atr_regime=high"
                ),
            ],
            "stability_score": [
                0.60,
                0.55,
                0.70,
                0.40,
                0.35,
                0.90,
            ],
        }
    )

    three_way_summary = pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London__weekday=Monday"
                    "__atr_regime=high"
                ),
            ],
            "rank": [1],
            "stability_score": [0.90],
        }
    )

    config_path.write_text(
        """
candidate_discovery:
  dimensions:
    month:
      - January
      - February
"""
    )

    candidate_stability.to_csv(
        stability_path,
        index=False,
    )

    three_way_summary.to_csv(
        summary_path,
        index=False,
    )

    result = run(
        candidate_stability_path=stability_path,
        three_way_summary_path=summary_path,
        output_path=output_path,
        max_base_candidates=10,
        config_path=config_path,
    )

    assert output_path.exists()

    written = pd.read_csv(output_path)

    expected_candidates = {
        (
            "session=London__weekday=Monday"
            "__atr_regime=high__month=January"
        ),
        (
            "session=London__weekday=Monday"
            "__atr_regime=high__month=February"
        ),
    }

    assert set(result["candidate"]) == expected_candidates
    assert set(written["candidate"]) == expected_candidates
