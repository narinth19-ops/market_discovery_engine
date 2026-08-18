from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_execution_release_bridge import (
    ConfirmationExecutionReleaseBridge,
)


@dataclass(frozen=True)
class ConfirmationReleaseExecutionBridge:
    bridge: ConfirmationExecutionReleaseBridge

    def __init__(
        self,
        *,
        bridge: ConfirmationExecutionReleaseBridge,
    ) -> None:
        if not isinstance(
            bridge,
            ConfirmationExecutionReleaseBridge,
        ):
            raise TypeError(
                "bridge must be ConfirmationExecutionReleaseBridge"
            )

        object.__setattr__(
            self,
            "bridge",
            bridge,
        )
