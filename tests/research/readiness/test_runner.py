from __future__ import annotations

import pytest

from src.research.readiness.runner import (
    DiscoveryReadinessRunner,
)


class FakeCheck:
    def __init__(self, passed: bool):
        self.passed = passed

    def run(self):
        return self


def test_readiness_runner_requires_checks():
    from src.research.readiness.runner import (
        DiscoveryReadinessRunner,
    )

    runner = DiscoveryReadinessRunner(
        checks=(),
    )

    report = runner.run()

    assert report.is_ready is True


def test_readiness_runner_returns_report_when_checks_pass():
    runner = DiscoveryReadinessRunner(
        checks=(
            FakeCheck(True),
        )
    )

    report = runner.run()

    assert report.is_ready is True


def test_readiness_runner_fails_when_one_check_fails():
    runner = DiscoveryReadinessRunner(
        checks=(
            FakeCheck(True),
            FakeCheck(False),
        )
    )

    report = runner.run()

    assert report.is_ready is False
