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


from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.reporting.baseline_candidate_stability import (
    BaselineCandidateStability,
)
from src.research.policy.forward_years import (
    PARTIAL_FORWARD_YEARS,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_REGISTRY_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_registry.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "baseline_candidate_stability.csv"
)

DEFAULT_CACHE_DIR = (
    PROJECT_ROOT
    / "data"
    / "cache"
    / "observations"
)


def run(
    *,
    registry_path: str | Path = DEFAULT_REGISTRY_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    repository=None,
    report=None,
    partial_forward_years: set[int] | None = PARTIAL_FORWARD_YEARS,
) -> pd.DataFrame:

    registry_path = Path(registry_path)
    output_path = Path(output_path)

    if repository is None:
        repository = ObservationCacheRepository(
            DEFAULT_CACHE_DIR
        )

    registry = pd.read_csv(
        registry_path
    )

    if report is None:
        report = BaselineCandidateStability()

    result = report.run_registry(
        registry=registry,
        repository=repository,
        partial_forward_years=partial_forward_years,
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
        "Baseline candidate stability generated:"
    )
    print(DEFAULT_OUTPUT_PATH)
    print(
        f"Rows: {len(result)}"
    )


if __name__ == "__main__":
    main()
