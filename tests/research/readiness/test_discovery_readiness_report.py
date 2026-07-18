import pytest


def test_discovery_readiness_report_requires_implementation():
    from src.research.readiness.report import (
        DiscoveryReadinessReport,
    )

    report = DiscoveryReadinessReport([])

    assert report.is_ready is True
