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


from scripts.run_candidate_stability_report import (  # noqa: E402
    run as run_candidate_stability_report,
)


DEFAULT_INPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_expansion_walk_forward.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_expansion_stability.csv"
)


def run(
    *,
    input_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    minimum_reliable_sample_count: int = 100,
) -> pd.DataFrame:
    return run_candidate_stability_report(
        input_path=input_path,
        output_path=output_path,
        minimum_reliable_sample_count=minimum_reliable_sample_count,
    )


def main() -> None:
    result = run()

    print(
        "Candidate expansion stability report generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Candidates: {len(result)}"
    )


if __name__ == "__main__":
    main()
