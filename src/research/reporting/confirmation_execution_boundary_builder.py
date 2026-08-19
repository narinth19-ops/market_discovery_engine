from __future__ import annotations

from src.research.reporting.confirmation_execution_boundary import (
    ConfirmationExecutionBoundary,
)

from src.research.reporting.confirmation_execution_runtime import (
    ConfirmationExecutionResult,
)


class ConfirmationExecutionBoundaryBuilder:
    def build(
        self,
        *,
        result: ConfirmationExecutionResult,
    ) -> ConfirmationExecutionBoundary:

        if not isinstance(
            result,
            ConfirmationExecutionResult,
        ):
            raise TypeError(
                "result must be ConfirmationExecutionResult"
            )

        return ConfirmationExecutionBoundary(
            candidate_manifest_identity=(
                result.candidate_manifest_identity
            ),
            execution_contract_identity=(
                result.execution_contract_identity
            ),
            future_input_identity=(
                result.future_input_identity
            ),
            result_identity=(
                result.result_identity
            ),
        )
