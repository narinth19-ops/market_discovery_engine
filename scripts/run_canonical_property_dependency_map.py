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


from src.research.analysis.canonical_property_dependency_map import (  # noqa: E402
    CanonicalPropertyDependencyMap,
)


DEFAULT_ATTRIBUTION_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_property_attribution.csv"
)

DEFAULT_INTERACTION_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_interaction_contribution.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_property_dependency_map.csv"
)


def run(
    *,
    attribution_path: str | Path = DEFAULT_ATTRIBUTION_PATH,
    interaction_path: str | Path = DEFAULT_INTERACTION_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:

    attribution = pd.read_csv(
        attribution_path
    )

    interaction = pd.read_csv(
        interaction_path
    )

    result = CanonicalPropertyDependencyMap().build(
        attribution=attribution,
        interaction=interaction,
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
        "Canonical property dependency map generated:"
    )

    print(
        DEFAULT_OUTPUT_PATH
    )

    print(
        f"Dependencies: {len(result)}"
    )


if __name__ == "__main__":
    main()
