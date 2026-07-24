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


from src.research.analysis.refinement_frontier_completeness_audit import (  # noqa: E402
    RefinementFrontierCompletenessAudit,
)


DEFAULT_HIERARCHY_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_family_hierarchy.csv"
)

DEFAULT_FRONTIER_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_expansion_frontier.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_frontier_completeness_audit.csv"
)


def run(
    *,
    hierarchy_path: str | Path = DEFAULT_HIERARCHY_PATH,
    frontier_path: str | Path = DEFAULT_FRONTIER_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    hierarchy = pd.read_csv(
        hierarchy_path
    )

    frontier = pd.read_csv(
        frontier_path
    )

    audit = RefinementFrontierCompletenessAudit()

    result = audit.build(
        hierarchy=hierarchy,
        frontier=frontier,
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
        "Refinement frontier completeness audit generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Coverage ratio: {result.loc[0, 'coverage_ratio']}"
    )


if __name__ == "__main__":
    main()
