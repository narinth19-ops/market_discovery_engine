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
    / "expansion_dominance_summary.csv"
)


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

    total_candidates = len(source)

    canonical = source[
        source["classification"]
        == "canonical_child"
    ]

    dominated = source[
        source["classification"]
        != "canonical_child"
    ]

    result = pd.DataFrame(
        [
            {
                "total_candidates": total_candidates,
                "canonical_candidates": len(canonical),
                "dominated_candidates": len(dominated),
                "canonical_ratio": (
                    len(canonical) / total_candidates
                    if total_candidates
                    else 0.0
                ),
                "canonical_mean_incremental_score": (
                    canonical[
                        "incremental_edge_score"
                    ].mean()
                    if not canonical.empty
                    else 0.0
                ),
                "canonical_mean_stability": (
                    canonical[
                        "expansion_stability_score"
                    ].mean()
                    if not canonical.empty
                    else 0.0
                ),
            }
        ]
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
        "Expansion dominance summary generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Candidates: {result.loc[0, 'total_candidates']}"
    )


if __name__ == "__main__":
    main()
