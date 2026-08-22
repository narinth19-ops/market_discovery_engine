from __future__ import annotations


def test_confirmation_release_execution_bridge_verifier_exists() -> None:
    from src.research.reporting.confirmation_release_execution_bridge_verifier import (
        verify_confirmation_release_execution_bridge_identity,
    )

    assert verify_confirmation_release_execution_bridge_identity is not None


def test_confirmation_release_execution_bridge_verifier_accepts_valid_identity() -> None:
    from src.research.reporting.confirmation_execution_release_bridge import (
        ConfirmationExecutionReleaseBridge,
    )
    from src.research.reporting.confirmation_release_execution_bridge import (
        ConfirmationReleaseExecutionBridge,
    )
    from src.research.reporting.confirmation_release_execution_bridge_verifier import (
        verify_confirmation_release_execution_bridge_identity,
    )

    source_bridge = ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    bridge = ConfirmationReleaseExecutionBridge(
        bridge=source_bridge,
    )

    verified = (
        verify_confirmation_release_execution_bridge_identity(
            release_execution_bridge_identity=(
                bridge.release_execution_bridge_identity
            ),
            bridge_identity=(
                source_bridge.bridge_identity
            ),
        )
    )

    assert verified == (
        bridge.release_execution_bridge_identity
    )


def test_confirmation_release_execution_bridge_verifier_rejects_identity_mutation() -> None:
    from src.research.reporting.confirmation_execution_release_bridge import (
        ConfirmationExecutionReleaseBridge,
    )
    from src.research.reporting.confirmation_release_execution_bridge import (
        ConfirmationReleaseExecutionBridge,
    )
    from src.research.reporting.confirmation_release_execution_bridge_verifier import (
        verify_confirmation_release_execution_bridge_identity,
    )

    source_bridge = ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    bridge = ConfirmationReleaseExecutionBridge(
        bridge=source_bridge,
    )

    try:
        verify_confirmation_release_execution_bridge_identity(
            release_execution_bridge_identity=(
                "sha256:" + "9" * 64
            ),
            bridge_identity=(
                source_bridge.bridge_identity
            ),
        )
    except ValueError:
        return

    raise AssertionError(
        "verifier must reject identity mutation"
    )


def test_confirmation_release_execution_bridge_verifier_rejects_malformed_identity() -> None:
    from src.research.reporting.confirmation_release_execution_bridge_verifier import (
        verify_confirmation_release_execution_bridge_identity,
    )

    try:
        verify_confirmation_release_execution_bridge_identity(
            release_execution_bridge_identity="invalid",
            bridge_identity="sha256:" + "1" * 64,
        )
    except ValueError:
        return

    raise AssertionError(
        "verifier must reject malformed identity"
    )
