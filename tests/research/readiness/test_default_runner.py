from __future__ import annotations


def test_default_runner_returns_ready_report():
    from src.research.readiness.default_runner import (
        run_discovery_readiness,
    )

    report = run_discovery_readiness()

    assert report.is_ready is True
