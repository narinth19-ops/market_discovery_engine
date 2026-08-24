from __future__ import annotations


def test_phase3_robustness_execution_boundary_verifier_exists() -> None:
    from src.research.strategy.phase3_robustness_execution_boundary_verifier import (
        verify_phase3_robustness_execution_boundary,
    )

    assert callable(
        verify_phase3_robustness_execution_boundary
    )


def test_phase3_robustness_execution_boundary_verifier_accepts_valid_boundary() -> None:
    from src.research.strategy.phase3_robustness_execution_boundary import (
        Phase3RobustnessExecutionBoundary,
    )
    from src.research.strategy.phase3_robustness_execution_boundary_verifier import (
        verify_phase3_robustness_execution_boundary,
    )

    boundary = Phase3RobustnessExecutionBoundary(
        execution_request_identity=(
            "sha256:" + ("a" * 64)
        ),
        boundary_identity=(
            "sha256:" + ("b" * 64)
        ),
    )

    assert (
        verify_phase3_robustness_execution_boundary(boundary)
        is True
    )


def test_phase3_robustness_execution_boundary_verifier_rejects_invalid_object() -> None:
    from src.research.strategy.phase3_robustness_execution_boundary_verifier import (
        verify_phase3_robustness_execution_boundary,
    )

    assert (
        verify_phase3_robustness_execution_boundary(object())
        is False
    )
