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


DEFAULT_SURVIVOR_PATH = (
    PROJECT_ROOT
    / "results"
    / "expansion_survivor_registry.csv"
)

DEFAULT_VALIDATED_REGISTRY_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_registry.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "expansion_hierarchy_audit.csv"
)


OUTPUT_COLUMNS = [
    "candidate",
    "base_candidate",
    "return_gain",
    "incremental_edge_score",
    "expansion_stability_score",
    "hierarchy_classification",
]


def run(
    *,
    survivor_path: str | Path = DEFAULT_SURVIVOR_PATH,
    validated_registry_path: str | Path = DEFAULT_VALIDATED_REGISTRY_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    survivor_path = Path(survivor_path)
    validated_registry_path = Path(validated_registry_path)
    output_path = Path(output_path)

    survivors = pd.read_csv(
        survivor_path
    )

    validated = pd.read_csv(
        validated_registry_path
    )

    required = {
        "candidate",
        "base_candidate",
        "return_gain",
        "incremental_edge_score",
        "expansion_stability_score",
    }

    missing = required - set(survivors.columns)

    if missing:
        raise ValueError(
            "Missing required survivor columns: "
            f"{sorted(missing)}"
        )

    validated_candidates = set(
        validated["candidate"]
        .dropna()
        .astype(str)
    )

    result = survivors.copy(
        deep=True
    )

    result["hierarchy_classification"] = (
        "redundant_child"
    )

    base_exists = (
        result["base_candidate"]
        .isin(validated_candidates)
    )

    result.loc[
        base_exists
        & (
            result["return_gain"] > 0
        )
        & (
            result["incremental_edge_score"] > 0
        )
        & (
            result["expansion_stability_score"] > 0
        ),
        "hierarchy_classification",
    ] = "surviving_refinement"

    result.loc[
        base_exists
        & (
            result["return_gain"] <= 0
        )
        & (
            result["expansion_stability_score"] > 0
        ),
        "hierarchy_classification",
    ] = "weak_refinement"

    result = result.loc[
        :,
        OUTPUT_COLUMNS,
    ]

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
        "Expansion hierarchy audit generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Candidates: {len(result)}"
    )


if __name__ == "__main__":
    main()
