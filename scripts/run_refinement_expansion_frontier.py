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


from src.research.analysis.refinement_expansion_frontier import (  # noqa: E402
    RefinementExpansionFrontier,
)


DEFAULT_REGISTRY_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_property_registry.csv"
)

DEFAULT_DOMINANCE_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_property_dominance_audit.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_expansion_frontier.csv"
)


def run(
    *,
    registry_path: str | Path = DEFAULT_REGISTRY_PATH,
    dominance_path: str | Path = DEFAULT_DOMINANCE_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    registry = pd.read_csv(
        registry_path
    )

    dominance = pd.read_csv(
        dominance_path
    )

    frontier = RefinementExpansionFrontier()

    result = frontier.build(
        registry=registry,
        dominance=dominance,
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
        "Refinement expansion frontier generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Frontier edges: {len(result)}"
    )


if __name__ == "__main__":
    main()
