from __future__ import annotations

from src.research.reporting.confirmation_execution_boundary import (
    ConfirmationExecutionBoundary,
)

from src.research.reporting.confirmation_execution_package import (
    ConfirmationExecutionPackage,
)

from src.research.reporting.confirmation_execution_package_verifier import (
    verify_confirmation_execution_package_identity,
)

from src.research.reporting.confirmation_execution_runtime import (
    ConfirmationExecutionResult,
)


class ConfirmationExecutionPackageBuilder:
    def build(
        self,
        *,
        result: ConfirmationExecutionResult,
        boundary: ConfirmationExecutionBoundary,
    ) -> ConfirmationExecutionPackage:

        if not isinstance(
            result,
            ConfirmationExecutionResult,
        ):
            raise TypeError(
                "result must be ConfirmationExecutionResult"
            )

        if not isinstance(
            boundary,
            ConfirmationExecutionBoundary,
        ):
            raise TypeError(
                "boundary must be ConfirmationExecutionBoundary"
            )

        package = ConfirmationExecutionPackage(
            candidate_manifest_identity=(
                result.candidate_manifest_identity
            ),
            execution_contract_identity=(
                result.execution_contract_identity
            ),
            execution_identity=(
                result.execution_identity
            ),
            future_input_identity=(
                result.future_input_identity
            ),
            execution_boundary_identity=(
                boundary.boundary_identity
            ),
            result_identity=(
                result.result_identity
            ),
        )

        verify_confirmation_execution_package_identity(
            package_identity=package.package_identity,
            candidate_manifest_identity=(
                package.candidate_manifest_identity
            ),
            execution_contract_identity=(
                package.execution_contract_identity
            ),
            execution_identity=(
                package.execution_identity
            ),
            future_input_identity=(
                package.future_input_identity
            ),
            execution_boundary_identity=(
                package.execution_boundary_identity
            ),
            result_identity=(
                package.result_identity
            ),
        )

        return package
