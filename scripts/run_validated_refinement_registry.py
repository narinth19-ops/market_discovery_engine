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
    / "expansion_hierarchy_audit.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_refinement_registry.csv"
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
    hierarchy_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    hierarchy_path = Path(hierarchy_path)
    output_path = Path(output_path)

    if not hierarchy_path.exists():
        raise FileNotFoundError(
            f"Input file does not exist: {hierarchy_path}"
        )

    source = pd.read_csv(
        hierarchy_path
    )

    required = set(OUTPUT_COLUMNS)

    missing = (
        required
        - set(source.columns)
    )

    if missing:
        raise ValueError(
            "Missing required columns: "
            f"{sorted(missing)}"
        )

    result = (
        source.loc[
            source["hierarchy_classification"]
            == "surviving_refinement"
        ]
        .loc[
            :,
            OUTPUT_COLUMNS,
        ]
        .reset_index(drop=True)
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
        "Validated refinement registry generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Candidates: {len(result)}"
    )


if __name__ == "__main__":
    main()
