from __future__ import annotations

from src.research.quality.baseline_quality_gate import (
    BaselineQualityGate,
)


def test_baseline_quality_gate_passes_valid_baseline():

    result = BaselineQualityGate().validate(
        validated_edge_count=34,
        market_property_count=5,
        stability_available=True,
        readiness_passed=True,
    )

    assert result.passed is True
    assert result.failed_checks == ()


def test_baseline_quality_gate_rejects_missing_stability():

    result = BaselineQualityGate().validate(
        validated_edge_count=34,
        market_property_count=5,
        stability_available=False,
        readiness_passed=True,
    )

    assert result.passed is False
    assert (
        "stability_available"
        in result.failed_checks
    )
