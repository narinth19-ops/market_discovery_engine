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


DEFAULT_INPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_refinement_registry.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_cluster_analysis.csv"
)


OUTPUT_COLUMNS = [
    "cluster_id",
    "added_dimension",
    "added_value",
    "member_count",
    "mean_return_gain",
    "mean_incremental_edge_score",
    "mean_stability_score",
]


def _extract_added_condition(
    candidate: str,
    base_candidate: str,
) -> tuple[str, str]:
    candidate_parts = set(
        candidate.split("__")
    )

    base_parts = set(
        base_candidate.split("__")
    )

    added = (
        candidate_parts
        - base_parts
    )

    if len(added) != 1:
        raise ValueError(
            "Expected exactly one added condition"
        )

    expression = added.pop()

    dimension, value = expression.split(
        "=",
        maxsplit=1,
    )

    return dimension, value


def run(
    *,
    input_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    source = pd.read_csv(
        input_path
    )

    required = {
        "candidate",
        "base_candidate",
        "return_gain",
        "incremental_edge_score",
        "expansion_stability_score",
        "hierarchy_classification",
    }

    missing = (
        required
        - set(source.columns)
    )

    if missing:
        raise ValueError(
            "Missing required columns: "
            f"{sorted(missing)}"
        )

    source = source[
        source["hierarchy_classification"]
        == "surviving_refinement"
    ].copy()

    extracted = source.apply(
        lambda row: _extract_added_condition(
            row["candidate"],
            row["base_candidate"],
        ),
        axis=1,
    )

    source["added_dimension"] = [
        item[0]
        for item in extracted
    ]

    source["added_value"] = [
        item[1]
        for item in extracted
    ]

    result = (
        source.groupby(
            [
                "added_dimension",
                "added_value",
            ],
            dropna=False,
        )
        .agg(
            member_count=(
                "candidate",
                "count",
            ),
            mean_return_gain=(
                "return_gain",
                "mean",
            ),
            mean_incremental_edge_score=(
                "incremental_edge_score",
                "mean",
            ),
            mean_stability_score=(
                "expansion_stability_score",
                "mean",
            ),
        )
        .reset_index()
    )

    result.insert(
        0,
        "cluster_id",
        [
            f"REFINEMENT_{i:04d}"
            for i in range(
                1,
                len(result) + 1,
            )
        ],
    )

    result = result[
        OUTPUT_COLUMNS
    ].sort_values(
        by=[
            "mean_incremental_edge_score",
            "mean_stability_score",
        ],
        ascending=False,
    ).reset_index(
        drop=True
    )

    output_path = Path(
        output_path
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result.to_csv(
        output_path,
        index=False,
    )

    return result


def main() -> None:
    result = run()

    print(
        "Refinement cluster analysis generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Clusters: {len(result)}"
    )


if __name__ == "__main__":
    main()
