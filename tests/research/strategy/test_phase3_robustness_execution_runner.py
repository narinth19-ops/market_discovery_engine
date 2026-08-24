from __future__ import annotations

from dataclasses import is_dataclass


def test_phase3_robustness_execution_runner_exists() -> None:
    from src.research.strategy.phase3_robustness_execution_runner import (
        Phase3RobustnessExecutionRunner,
    )

    assert is_dataclass(
        Phase3RobustnessExecutionRunner
    )


def test_phase3_robustness_execution_runner_is_frozen_authority_carrier() -> None:
    from src.research.strategy.phase3_robustness_execution_runner import (
        Phase3RobustnessExecutionRunner,
    )

    assert (
        Phase3RobustnessExecutionRunner
        .__dataclass_params__
        .frozen
    )


def test_phase3_robustness_execution_runner_exposes_execute_boundary() -> None:
    from src.research.strategy.phase3_robustness_execution_runner import (
        Phase3RobustnessExecutionRunner,
    )

    assert callable(
        getattr(
            Phase3RobustnessExecutionRunner,
            "execute",
            None,
        )
    )
