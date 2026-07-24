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


from src.research.analysis.refinement_family_robustness import (  # noqa: E402
    RefinementFamilyRobustness,
)


DEFAULT_HIERARCHY_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_family_hierarchy.csv"
)

DEFAULT_WALK_FORWARD_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_expansion_walk_forward.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_family_robustness.csv"
)


def run(
    *,
    hierarchy_path: str | Path = DEFAULT_HIERARCHY_PATH,
    walk_forward_path: str | Path = DEFAULT_WALK_FORWARD_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    hierarchy = pd.read_csv(
        hierarchy_path
    )

    walk_forward = pd.read_csv(
        walk_forward_path
    )

    analyzer = RefinementFamilyRobustness()

    result = analyzer.build(
        hierarchy=hierarchy,
        walk_forward=walk_forward,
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
        "Refinement family robustness generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Families: {len(result)}"
    )


if __name__ == "__main__":
    main()
