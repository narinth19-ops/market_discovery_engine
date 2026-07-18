from __future__ import annotations

from pathlib import Path


def test_factory_check_runs_inside_readiness_runner():
    from src.research.readiness.factory import (
        build_run_config_readiness_check,
    )
    from src.research.readiness.runner import (
        DiscoveryReadinessRunner,
    )

    check = build_run_config_readiness_check(
        Path(
            "configs/research/candidate_discovery.yaml"
        ),
        partial_forward_years={
            2026,
        },
    )

    report = DiscoveryReadinessRunner(
        checks=[
            check,
        ]
    ).run()

    assert report.is_ready is True
