from __future__ import annotations


def test_default_runner_returns_ready_report():

    from src.research.readiness.default_runner import (
        run_discovery_readiness,
    )

    report = run_discovery_readiness()

    assert report.is_ready is True


def test_default_runner_contains_market_property_check():

    from src.research.readiness.default_runner import (
        run_discovery_readiness,
    )

    report = run_discovery_readiness()

    assert any(
        check.__class__.__name__
        == "MarketPropertyRegistryReadinessResult"
        for check in report.checks
    )


def test_default_runner_contains_edge_stability_check():

    from src.research.readiness.default_runner import (
        run_discovery_readiness,
    )

    report = run_discovery_readiness()

    assert any(
        check.__class__.__name__
        == "EdgeStabilityReadinessResult"
        for check in report.checks
    )
