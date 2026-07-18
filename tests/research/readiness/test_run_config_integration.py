from __future__ import annotations


def test_run_config_check_can_run_inside_readiness_runner():
    from src.research.readiness.runner import (
        DiscoveryReadinessRunner,
    )
    from src.research.readiness.run_config_check import (
        RunConfigReadinessCheck,
    )

    runner = DiscoveryReadinessRunner(
        checks=[
            RunConfigReadinessCheck(
                dimensions={
                    "session": [
                        "Asia",
                    ],
                },
                max_depth=3,
                partial_forward_years={
                    2026,
                },
            ),
        ]
    )

    report = runner.run()

    assert report.is_ready is True
