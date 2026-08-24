"""Verifier boundary for Phase-3 robustness execution authority."""

from __future__ import annotations

from .phase3_robustness_execution_boundary import (
    Phase3RobustnessExecutionBoundary,
)


def verify_phase3_robustness_execution_boundary(
    boundary: object,
) -> bool:
    if not isinstance(
        boundary,
        Phase3RobustnessExecutionBoundary,
    ):
        return False

    return (
        isinstance(
            boundary.execution_request_identity,
            str,
        )
        and boundary.execution_request_identity.startswith(
            "sha256:"
        )
        and isinstance(
            boundary.boundary_identity,
            str,
        )
        and boundary.boundary_identity.startswith(
            "sha256:"
        )
    )
