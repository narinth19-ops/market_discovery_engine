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
    / "expansion_dominance_report.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "expansion_survivor_registry.csv"
)


OUTPUT_COLUMNS = [
    "candidate",
    "base_candidate",
    "return_gain",
    "incremental_edge_score",
    "expansion_stability_score",
    "classification",
]


def run(
    *,
    input_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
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

    result = source[
        source["classification"]
        == "canonical_child"
    ].copy()

    result = (
        result.loc[
            :,
            OUTPUT_COLUMNS,
        ]
        .reset_index(drop=True)
    )

    resolved_output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result.to_csv(
        resolved_output,
        index=False,
    )

    return result


def main() -> None:
    result = run()

    print(
        "Expansion survivor registry generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Candidates: {len(result)}"
    )


if __name__ == "__main__":
    main()
