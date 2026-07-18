from pathlib import Path

from src.research.readiness.discovery_check import (
    DiscoveryExecutionReadinessCheck,
)
from src.research.readiness.runner import (
    DiscoveryReadinessRunner,
)


def test_discovery_check_integrates_with_readiness_runner(
    tmp_path: Path,
):
    script = tmp_path / "run_candidate_discovery.py"
    config = tmp_path / "candidate_discovery.yaml"

    script.write_text(
        "print('discovery')"
    )

    config.write_text(
        """
candidate_discovery:
  dimensions:
    session:
      - Asia
"""
    )

    runner = DiscoveryReadinessRunner(
        checks=(
            DiscoveryExecutionReadinessCheck(
                discovery_script_path=script,
                config_path=config,
            ),
        )
    )

    report = runner.run()

    assert report.is_ready is True
