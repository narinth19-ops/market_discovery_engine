from __future__ import annotations


def test_default_runner_contains_statistical_validation_check():
    from src.research.readiness.default_runner import (
        run_discovery_readiness,
    )

    report = run_discovery_readiness()

    result_types = {
        type(check).__name__
        for check in report.checks
    }

    assert (
        "StatisticalValidationReadinessResult"
        in result_types
    )
