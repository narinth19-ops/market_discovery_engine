from __future__ import annotations

from pathlib import Path

from src.research.candidate.config import (
    CandidateDiscoveryConfigLoader,
)
from src.research.readiness.run_config_check import (
    RunConfigReadinessCheck,
)


def build_run_config_readiness_check(
    config_path: str | Path,
    *,
    partial_forward_years: set[int],
) -> RunConfigReadinessCheck:
    config = CandidateDiscoveryConfigLoader().load(
        config_path
    )

    return RunConfigReadinessCheck(
        dimensions=config.dimensions,
        max_depth=config.max_depth,
        partial_forward_years=partial_forward_years,
    )
