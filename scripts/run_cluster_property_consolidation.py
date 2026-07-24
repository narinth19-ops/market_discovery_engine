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


from src.research.reporting.cluster_property_consolidation import (  # noqa: E402
    ClusterPropertyConsolidationReportBuilder,
)


DEFAULT_INPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_edge_map_summary.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "cluster_property_consolidation.csv"
)


def run(
    *,
    input_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:

    source = pd.read_csv(
        input_path
    )

    builder = ClusterPropertyConsolidationReportBuilder()

    result = builder.build(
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
        "Cluster property consolidation generated:"
    )

    print(
        DEFAULT_OUTPUT_PATH
    )

    print(
        f"Properties: {len(result)}"
    )


if __name__ == "__main__":
    main()
