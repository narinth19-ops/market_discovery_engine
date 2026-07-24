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


from src.research.analysis.canonical_edge_map_summary import (  # noqa: E402
    CanonicalEdgeMapSummary,
)


DEFAULT_RESEARCH_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_edge_research_summary.csv"
)

DEFAULT_OVERLAP_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_edge_cluster_overlap_audit.csv"
)

DEFAULT_VALIDATED_CLUSTER_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_clusters.csv"
)

DEFAULT_CLUSTER_RESEARCH_PATH = (
    PROJECT_ROOT
    / "results"
    / "edge_cluster_research_audit.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_edge_map_summary.csv"
)


def run(
    *,
    research_path: str | Path = DEFAULT_RESEARCH_PATH,
    overlap_path: str | Path = DEFAULT_OVERLAP_PATH,
    validated_cluster_path: str | Path = DEFAULT_VALIDATED_CLUSTER_PATH,
    cluster_research_path: str | Path = DEFAULT_CLUSTER_RESEARCH_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    research = pd.read_csv(
        research_path
    )

    overlap = pd.read_csv(
        overlap_path
    )

    validated_clusters = pd.read_csv(
        validated_cluster_path
    )

    cluster_research = pd.read_csv(
        cluster_research_path
    )

    analyzer = CanonicalEdgeMapSummary()

    result = analyzer.build(
        research,
        overlap,
        validated_clusters,
        cluster_research,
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
        "Canonical edge map summary generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Rows: {len(result)}"
    )


if __name__ == "__main__":
    main()
