from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


from src.research.candidate.stability_analyzer import (  # noqa: E402
    CandidateStabilityAnalyzer,
)
DEFAULT_INPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_discovery_walk_forward.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_stability.csv"
)

REQUIRED_WALK_FORWARD_COLUMNS = {
    "candidate",
    "train_start_year",
    "train_end_year",
    "test_year",
    "mean_r",
    "count",
}


def normalize_walk_forward_schema(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Convert the candidate discovery walk-forward schema into
    the generic schema required by CandidateStabilityAnalyzer.

    Production mapping:

    test_year -> fold
    mean_r    -> mean_outcome
    count     -> sample_count
    """

    missing = (
        REQUIRED_WALK_FORWARD_COLUMNS
        - set(df.columns)
    )

    if missing:
        raise ValueError(
            "Missing required walk-forward columns: "
            f"{sorted(missing)}"
        )

    normalized = (
        df.loc[
            :,
            [
                "candidate",
                "train_start_year",
                "train_end_year",
                "test_year",
                "mean_r",
                "count",
            ],
        ]
        .copy(deep=True)
        .rename(
            columns={
                "mean_r": "mean_outcome",
                "count": "sample_count",
            }
        )
    )

    normalized["fold"] = (
        normalized["train_start_year"]
        .astype("Int64")
        .astype(str)
        + "-"
        + normalized["train_end_year"]
        .astype("Int64")
        .astype(str)
        + "->"
        + normalized["test_year"]
        .astype("Int64")
        .astype(str)
    )

    normalized = normalized[
        [
            "candidate",
            "fold",
            "mean_outcome",
            "sample_count",
        ]
    ]

    valid_mask = (
        normalized[
            [
                "candidate",
                "fold",
                "mean_outcome",
                "sample_count",
            ]
        ]
        .notna()
        .all(axis=1)
        & (normalized["sample_count"] > 0)
    )

    normalized = (
        normalized.loc[valid_mask]
        .reset_index(drop=True)
    )

    if normalized.empty:
        raise ValueError(
            "No valid walk-forward rows remain "
            "after schema normalization"
        )

    return normalized


def run(
    *,
    input_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    minimum_reliable_sample_count: int = 100,
) -> pd.DataFrame:
    resolved_input = Path(input_path)
    resolved_output = Path(output_path)

    if not resolved_input.exists():
        raise FileNotFoundError(
            f"Input file does not exist: {resolved_input}"
        )

    if not resolved_input.is_file():
        raise ValueError(
            f"Input path must be a file: {resolved_input}"
        )

    source = pd.read_csv(
        resolved_input
    )

    normalized = normalize_walk_forward_schema(
        source
    )

    expected_fold_count = int(
        normalized["fold"].nunique()
    )

    analyzer = CandidateStabilityAnalyzer(
        candidate_columns=("candidate",),
        fold_column="fold",
        outcome_column="mean_outcome",
        sample_count_column="sample_count",
        expected_fold_count=expected_fold_count,
        minimum_reliable_sample_count=(
            minimum_reliable_sample_count
        ),
    )

    resolved_output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result = analyzer.analyze(
        normalized
    )

    result.to_csv(
        resolved_output,
        index=False,
    )

    return result


def main() -> None:
    result = run()

    print(
        "Candidate stability report generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Candidates: {len(result)}"
    )


if __name__ == "__main__":
    main()
