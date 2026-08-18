from __future__ import annotations

from src.research.reporting.confirmation_execution_runtime import (
    ConfirmationExecutionResult,
)
from src.research.reporting.confirmation_result_identity_boundary import (
    compute_confirmation_result_identity,
)


def verify_confirmation_execution_result(
    value: ConfirmationExecutionResult,
) -> ConfirmationExecutionResult:
    if type(value) is not ConfirmationExecutionResult:
        raise TypeError(
            "value must be an exact ConfirmationExecutionResult"
        )

    execution_identity = (
        __import__(
            "src.research.provenance.canonical",
            fromlist=["compute_research_run_id"],
        ).compute_research_run_id(
            {
                "confirmation_execution_runtime_version": 1,
                "candidate_manifest_identity": (
                    value.candidate_manifest_identity
                ),
                "execution_contract_identity": (
                    value.execution_contract_identity
                ),
                "future_input_identity": (
                    value.future_input_identity
                ),
            }
        )
    )

    if value.execution_identity != execution_identity:
        raise ValueError(
            "confirmation execution identity mismatch"
        )

    expected = compute_confirmation_result_identity(
        confirmation_execution_identity=(
            execution_identity
        ),
        future_input_identity=(
            value.future_input_identity
        ),
    )

    if value.result_identity != expected:
        raise ValueError(
            "confirmation execution result identity mismatch"
        )

    return value
