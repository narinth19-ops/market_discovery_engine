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


from src.research.analysis.refinement_family_robustness_ranker import (  # noqa: E402
    RefinementFamilyRobustnessRanker,
)


DEFAULT_INPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_family_robustness.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_family_robustness_ranking.csv"
)


def run(
    *,
    input_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    source = pd.read_csv(
        input_path
    )

    ranker = RefinementFamilyRobustnessRanker()

    result = ranker.rank(
        source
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
        "Refinement family robustness ranking generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Families: {len(result)}"
    )


if __name__ == "__main__":
    main()
