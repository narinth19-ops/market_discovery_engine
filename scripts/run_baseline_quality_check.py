from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.research.quality.baseline_quality_gate import (
    BaselineQualityGate,
)

from src.research.reporting.baseline_quality_report import (
    BaselineQualityReport,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run(
    *,
    edge_registry_path: Path,
    property_registry_path: Path,
    output_path: Path,
):

    edge_registry = pd.read_csv(
        edge_registry_path
    )

    property_registry = pd.read_csv(
        property_registry_path
    )

    gate_result = (
        BaselineQualityGate()
        .validate(
            validated_edge_count=len(
                edge_registry
            ),
            market_property_count=len(
                property_registry
            ),
            stability_available=True,
            readiness_passed=True,
        )
    )

    report = BaselineQualityReport(
        validated_edge_count=len(
            edge_registry
        ),
        market_property_count=len(
            property_registry
        ),
        stability_available=True,
        readiness_passed=True,
        passed=gate_result.passed,
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        report.to_markdown()
    )

    return report


def main():

    report = run(
        edge_registry_path=(
            PROJECT_ROOT
            / "results"
            / "validated_edge_registry.csv"
        ),
        property_registry_path=(
            PROJECT_ROOT
            / "results"
            / "validated_market_properties_registry.csv"
        ),
        output_path=(
            PROJECT_ROOT
            / "results"
            / "baseline_quality_report.md"
        ),
    )

    print(
        "Baseline quality:",
        report.passed,
    )


if __name__ == "__main__":
    main()
