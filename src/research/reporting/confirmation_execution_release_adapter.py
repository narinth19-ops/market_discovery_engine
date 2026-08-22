from __future__ import annotations

from src.research.reporting.confirmation_execution_release_bridge import (
    ConfirmationExecutionReleaseBridge,
)
from src.research.reporting.confirmation_execution_release_bridge_verifier import (
    verify_confirmation_execution_release_bridge_identity,
)
from src.research.reporting.confirmation_release_execution_bridge import (
    ConfirmationReleaseExecutionBridge,
)


class ConfirmationExecutionReleaseAdapter:
    def __init__(
        self,
        *,
        release_execution,
    ) -> None:
        if not hasattr(
            release_execution,
            "execute",
        ):
            raise TypeError(
                "release_execution must expose execute"
            )

        self.release_execution = release_execution

    def execute(
        self,
        *,
        bridge,
    ):
        if not isinstance(
            bridge,
            ConfirmationExecutionReleaseBridge,
        ):
            raise TypeError(
                "bridge must be ConfirmationExecutionReleaseBridge"
            )

        verify_confirmation_execution_release_bridge_identity(
            bridge_identity=bridge.bridge_identity,
            execution_package_identity=(
                bridge.execution_package_identity
            ),
            execution_identity=bridge.execution_identity,
            result_identity=bridge.result_identity,
            publication_result=bridge.publication_result,
            release_identity=bridge.release_identity,
        )

        release_bridge = getattr(
            self.release_execution,
            "bridge",
            None,
        )

        if (
            not isinstance(
                release_bridge,
                ConfirmationReleaseExecutionBridge,
            )
            or release_bridge.bridge is not bridge
        ):
            raise ValueError(
                "release execution bridge carrier mismatch"
            )

        return self.release_execution.execute()
