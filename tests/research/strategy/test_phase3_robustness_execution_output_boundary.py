from __future__ import annotations

from dataclasses import fields


def test_phase3_robustness_execution_output_boundary_exists() -> None:
    from src.research.strategy.phase3_robustness_execution_output_boundary import (
        Phase3RobustnessExecutionOutputBoundary,
    )

    assert Phase3RobustnessExecutionOutputBoundary is not None


def test_phase3_robustness_execution_output_boundary_is_frozen_and_identity_bound() -> None:
    from src.research.strategy.phase3_robustness_execution_output_boundary import (
        Phase3RobustnessExecutionOutputBoundary,
    )

    params = Phase3RobustnessExecutionOutputBoundary.__dataclass_params__

    assert params.frozen is True

    names = {field.name for field in fields(
        Phase3RobustnessExecutionOutputBoundary
    )}

    assert names == {
        "execution_identity",
        "output_identity",
    }


def test_phase3_robustness_execution_output_boundary_rejects_missing_identity() -> None:
    from src.research.strategy.phase3_robustness_execution_output_boundary import (
        Phase3RobustnessExecutionOutputBoundary,
    )

    try:
        Phase3RobustnessExecutionOutputBoundary(
            execution_identity="",
            output_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "empty identities must fail"
        )
