from __future__ import annotations

from pathlib import Path


def test_build_run_config_readiness_check_from_config():
    from src.research.readiness.factory import (
        build_run_config_readiness_check,
    )

    config_file = Path(
        "configs/research/candidate_discovery.yaml"
    )

    check = build_run_config_readiness_check(
        config_file,
        partial_forward_years={
            2026,
        },
    )

    result = check.run()

    assert result.passed is True
