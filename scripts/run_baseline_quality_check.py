from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.research.readiness.default_runner import (
    run_discovery_readiness,
)

from src.research.robustness.edge_stability import (
    EdgeStabilityValidator,
)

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
    stability_input_path: Path,
    output_path: Path,
):

    edge_registry = pd.read_csv(
        edge_registry_path
    )

    property_registry = pd.read_csv(
        property_registry_path
    )

    stability_input = pd.read_csv(
        stability_input_path
    )

    stability_result = (
        EdgeStabilityValidator()
        .validate(
            stability_input
        )
    )

    stability_available = (
        not stability_result.empty
    )

    readiness_result = (
        run_discovery_readiness()
    )

    readiness_passed = (
        readiness_result.is_ready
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
            stability_available=(
                stability_available
            ),
            readiness_passed=(
                readiness_passed
            ),
        )
    )

    report = BaselineQualityReport(
        validated_edge_count=len(
            edge_registry
        ),
        market_property_count=len(
            property_registry
        ),
        stability_available=(
            stability_available
        ),
        readiness_passed=(
            readiness_passed
        ),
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
        stability_input_path=(
            PROJECT_ROOT
            / "results"
            / "candidate_discovery_walk_forward.csv"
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
