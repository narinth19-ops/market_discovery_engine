from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.run_expansion_discovery import (
    build_parser,
    run,
)


def test_build_parser() -> None:
    parser = build_parser()

    args = parser.parse_args([])

    assert isinstance(args.expansions, Path)
    assert isinstance(args.observations, Path)
    assert isinstance(args.output, Path)


def test_run_writes_expansion_evaluation_csv(
    tmp_path: Path,
) -> None:
    expansions_path = tmp_path / "candidate_expansion.csv"
    observations_path = tmp_path / "observations.csv"
    output_path = tmp_path / "candidate_expansion_evaluation.csv"

    pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                )
            ],
            "base_candidate": [
                (
                    "session=London"
                    "__weekday=Monday"
                    "__atr_regime=high"
                )
            ],
            "added_dimension": [
                "breakout_strength_bucket"
            ],
            "added_value": [
                "Q4"
            ],
        }
    ).to_csv(
        expansions_path,
        index=False,
    )

    pd.DataFrame(
        {
            "session": [
                "London",
                "London",
            ],
            "weekday": [
                "Monday",
                "Monday",
            ],
            "atr_regime": [
                "high",
                "high",
            ],
            "breakout_strength_bucket": [
                "Q4",
                "Q4",
            ],
            "outcome_value": [
                1.0,
                -0.5,
            ],
        }
    ).to_csv(
        observations_path,
        index=False,
    )

    result = run(
        expansions_path=expansions_path,
        observations_path=observations_path,
        output_path=output_path,
        min_samples=2,
    )

    assert output_path.exists()
    assert len(result) == 1

    row = result.iloc[0]

    assert row["sample_size"] == 2
    assert row["mean_outcome"] == 0.25
    assert row["win_rate"] == 0.5
    assert bool(row["meets_min_samples"]) is True
