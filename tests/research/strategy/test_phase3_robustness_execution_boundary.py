from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3_robustness_execution_boundary_exists() -> None:
    from src.research.strategy.phase3_robustness_execution_boundary import (
        Phase3RobustnessExecutionBoundary,
    )

    assert is_dataclass(
        Phase3RobustnessExecutionBoundary
    )


def test_phase3_robustness_execution_boundary_is_frozen_and_identity_bound() -> None:
    from src.research.strategy.phase3_robustness_execution_boundary import (
        Phase3RobustnessExecutionBoundary,
    )

    assert Phase3RobustnessExecutionBoundary.__dataclass_params__.frozen

    names = {
        field.name
        for field in fields(
            Phase3RobustnessExecutionBoundary
        )
    }

    assert names == {
        "execution_request_identity",
        "boundary_identity",
    }


def test_phase3_robustness_execution_boundary_rejects_missing_identity() -> None:
    from src.research.strategy.phase3_robustness_execution_boundary import (
        Phase3RobustnessExecutionBoundary,
    )

    try:
        Phase3RobustnessExecutionBoundary(
            execution_request_identity="",
            boundary_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "missing identities must fail"
        )
