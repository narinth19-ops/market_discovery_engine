from __future__ import annotations

from src.research.reporting.confirmation_execution_package import (
    ConfirmationExecutionPackage,
)

from src.research.reporting.confirmation_execution_release_bridge import (
    ConfirmationExecutionReleaseBridge,
)


class ConfirmationExecutionReleaseBridgeBuilder:
    def build(
        self,
        *,
        package: ConfirmationExecutionPackage,
        release_identity: str,
    ) -> ConfirmationExecutionReleaseBridge:

        if not isinstance(
            package,
            ConfirmationExecutionPackage,
        ):
            raise TypeError(
                "package must be ConfirmationExecutionPackage"
            )

        if not isinstance(
            release_identity,
            str,
        ):
            raise TypeError(
                "release_identity must be str"
            )

        return ConfirmationExecutionReleaseBridge(
            execution_package_identity=(
                package.package_identity
            ),
            execution_identity=(
                package.execution_identity
            ),
            result_identity=(
                package.result_identity
            ),
            release_identity=release_identity,
        )
