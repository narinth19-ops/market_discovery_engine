from __future__ import annotations

from pathlib import Path


def test_baseline_quality_check_generates_report(
    tmp_path: Path,
):

    from scripts.run_baseline_quality_check import (
        run,
    )

    output_path = (
        tmp_path
        / "baseline_quality_report.md"
    )

    result = run(
        edge_registry_path=Path(
            "results/validated_edge_registry.csv"
        ),
        property_registry_path=Path(
            "results/validated_market_properties_registry.csv"
        ),
        output_path=output_path,
    )

    assert output_path.exists()

    assert result.passed is True
