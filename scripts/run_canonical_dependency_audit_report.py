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


from src.research.reporting.canonical_dependency_audit_report import (  # noqa: E402
    CanonicalDependencyAuditReportBuilder,
)


DEFAULT_DEPENDENCY_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_property_dependency_map.csv"
)

DEFAULT_PROPERTIES_PATH = (
    PROJECT_ROOT
    / "results"
    / "cluster_property_consolidation.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_dependency_audit_report.csv"
)


def run(
    *,
    dependency_path: str | Path = DEFAULT_DEPENDENCY_PATH,
    properties_path: str | Path = DEFAULT_PROPERTIES_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:

    dependency = pd.read_csv(
        dependency_path
    )

    properties = pd.read_csv(
        properties_path
    )

    result = (
        CanonicalDependencyAuditReportBuilder()
        .build(
            dependency=dependency,
            properties=properties,
        )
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
        "Canonical dependency audit report generated:"
    )

    print(
        DEFAULT_OUTPUT_PATH
    )

    print(
        f"Dependencies: {len(result)}"
    )


if __name__ == "__main__":
    main()
