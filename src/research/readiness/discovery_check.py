from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.research.candidate.config import (
    CandidateDiscoveryConfigLoader,
)


@dataclass(frozen=True)
class DiscoveryExecutionReadinessResult:
    passed: bool
    message: str


class DiscoveryExecutionReadinessCheck:
    def __init__(
        self,
        *,
        discovery_script_path: Path,
        config_path: Path,
    ) -> None:
        self._discovery_script_path = discovery_script_path
        self._config_path = config_path

    def run(
        self,
    ) -> DiscoveryExecutionReadinessResult:
        if not self._discovery_script_path.exists():
            return DiscoveryExecutionReadinessResult(
                passed=False,
                message="Missing discovery script",
            )

        if not self._config_path.exists():
            return DiscoveryExecutionReadinessResult(
                passed=False,
                message="Missing discovery config",
            )

        try:
            config = CandidateDiscoveryConfigLoader().load(
                self._config_path
            )
        except Exception as error:
            return DiscoveryExecutionReadinessResult(
                passed=False,
                message=str(error),
            )

        if not config.dimensions:
            return DiscoveryExecutionReadinessResult(
                passed=False,
                message="Discovery config has no dimensions",
            )

        return DiscoveryExecutionReadinessResult(
            passed=True,
            message="Discovery execution readiness passed",
        )
