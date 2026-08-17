from __future__ import annotations

from src.research.reporting.confirmation_execution_boundary import (
    ConfirmationExecutionBoundary,
    compute_confirmation_execution_boundary_identity,
)


def verify_confirmation_execution_boundary(
    value: ConfirmationExecutionBoundary,
) -> ConfirmationExecutionBoundary:
    if not isinstance(
        value,
        ConfirmationExecutionBoundary,
    ):
        raise ValueError(
            "invalid confirmation execution boundary"
        )

    expected = (
        compute_confirmation_execution_boundary_identity(
            candidate_manifest_identity=(
                value.candidate_manifest_identity
            ),
            execution_contract_identity=(
                value.execution_contract_identity
            ),
            future_input_identity=(
                value.future_input_identity
            ),
            result_identity=value.result_identity,
        )
    )

    if value.boundary_identity != expected:
        raise ValueError(
            "confirmation execution boundary identity mismatch"
        )

    return value
