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


from src.research.analysis.refinement_edge_cluster_overlap_audit import (  # noqa: E402
    RefinementEdgeClusterOverlapAudit,
)


DEFAULT_REFINEMENT_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_edge_representative_registry.csv"
)

DEFAULT_CLUSTER_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_clusters.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_edge_cluster_overlap_audit.csv"
)


def run(
    *,
    refinement_path: str | Path = DEFAULT_REFINEMENT_PATH,
    cluster_path: str | Path = DEFAULT_CLUSTER_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    refinement = pd.read_csv(
        refinement_path
    )

    clusters = pd.read_csv(
        cluster_path
    )

    analyzer = RefinementEdgeClusterOverlapAudit()

    result = analyzer.build(
        refinement,
        clusters,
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
        "Refinement edge cluster overlap audit generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Rows: {len(result)}"
    )


if __name__ == "__main__":
    main()
