from pathlib import Path

from src.research.readiness.discovery_check import (
    DiscoveryExecutionReadinessCheck,
)


def test_discovery_check_passes_with_valid_dependencies(
    tmp_path: Path,
):
    script = tmp_path / "run.py"
    config = tmp_path / "config.yaml"

    script.write_text(
        "print('ok')"
    )

    config.write_text(
        """
candidate_discovery:
  dimensions:
    session:
      - Asia
"""
    )

    result = DiscoveryExecutionReadinessCheck(
        discovery_script_path=script,
        config_path=config,
    ).run()

    assert result.passed is True


def test_discovery_check_detects_missing_script(
    tmp_path: Path,
):
    result = DiscoveryExecutionReadinessCheck(
        discovery_script_path=tmp_path / "missing.py",
        config_path=tmp_path / "config.yaml",
    ).run()

    assert result.passed is False
