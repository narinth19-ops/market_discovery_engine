from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )

import pandas as pd

from src.research.robustness.property_survival import (
    MarketPropertySurvivalAnalyzer,
)


DEFAULT_REGISTRY_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_market_properties_registry.csv"
)

DEFAULT_WALK_FORWARD_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_expansion_walk_forward.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "baseline_property_survival_report.csv"
)


def run(
    *,
    registry_path: str | Path = DEFAULT_REGISTRY_PATH,
    walk_forward_path: str | Path = DEFAULT_WALK_FORWARD_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    analyzer=None,
) -> pd.DataFrame:

    registry_path = Path(registry_path)
    walk_forward_path = Path(walk_forward_path)
    output_path = Path(output_path)

    registry = pd.read_csv(
        registry_path
    )

    walk_forward = pd.read_csv(
        walk_forward_path
    )

    if analyzer is None:
        analyzer = MarketPropertySurvivalAnalyzer()

    result = analyzer.analyze(
        registry,
        walk_forward,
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
        "Baseline property survival generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Rows: {len(result)}"
    )


if __name__ == "__main__":
    main()
