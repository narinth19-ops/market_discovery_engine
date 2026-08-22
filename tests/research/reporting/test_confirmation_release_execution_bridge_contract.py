from __future__ import annotations

from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)


def test_confirmation_release_execution_accepts_release_bridge_contract() -> None:
    from src.research.reporting.confirmation_release_execution import (
        ConfirmationReleaseExecution,
    )

    from src.research.reporting.confirmation_execution_release_bridge import (
        ConfirmationExecutionReleaseBridge,
    )

    from src.research.reporting.confirmation_release_execution_bridge import (
        ConfirmationReleaseExecutionBridge,
    )

    source_bridge = ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    release_bridge = ConfirmationReleaseExecutionBridge(
        bridge=source_bridge,
    )

    from src.research.reporting.confirmation_release_authority import (
        ConfirmationReleaseAuthority,
    )

    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    authority = ConfirmationReleaseAuthority(
        publication_chain_identity="sha256:" + "5" * 64,
        release_chain_identity="sha256:" + "6" * 64,
        publication_package_identity="sha256:" + "7" * 64,
    )

    promotion = ConfirmationReleasePromotion(
        package=ConfirmationReleasePackage(
            release_execution_bridge_identity="sha256:" + "a" * 64,
            release_identity="sha256:" + "8" * 64,
            release_attestation_identity="sha256:" + "b" * 64,
            publication_identity="sha256:" + "c" * 64,
            result_identity="sha256:" + "d" * 64,
        ),
        )

    execution = ConfirmationReleaseExecution(
        bridge=release_bridge,
        authority=authority,
        promotion=promotion,
    )

    assert execution.bridge is release_bridge
