from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)

from src.research.reporting.confirmation_execution_release_bridge import (
    ConfirmationExecutionReleaseBridge,
)


CONFIRMATION_RELEASE_EXECUTION_BRIDGE_CONTRACT_VERSION = 1


def compute_confirmation_release_execution_bridge_identity(
    *,
    bridge_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_release_execution_bridge_contract_version": (
                CONFIRMATION_RELEASE_EXECUTION_BRIDGE_CONTRACT_VERSION
            ),
            "bridge_identity": bridge_identity,
        }
    )


@dataclass(frozen=True)
class ConfirmationReleaseExecutionBridge:
    bridge: ConfirmationExecutionReleaseBridge
    release_execution_bridge_identity: str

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

        object.__setattr__(
            self,
            "release_execution_bridge_identity",
            compute_confirmation_release_execution_bridge_identity(
                bridge_identity=bridge.bridge_identity,
            ),
        )
