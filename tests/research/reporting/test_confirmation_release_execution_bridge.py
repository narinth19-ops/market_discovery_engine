from __future__ import annotations


def test_confirmation_release_execution_bridge_exists() -> None:
    from src.research.reporting.confirmation_release_execution_bridge import (
        ConfirmationReleaseExecutionBridge,
    )

    assert ConfirmationReleaseExecutionBridge is not None


def test_confirmation_release_execution_bridge_requires_bridge() -> None:
    from src.research.reporting.confirmation_release_execution_bridge import (
        ConfirmationReleaseExecutionBridge,
    )

    try:
        ConfirmationReleaseExecutionBridge(
            bridge=None,
        )
    except TypeError:
        return

    raise AssertionError(
        "invalid release execution bridge must be rejected"
    )


def test_confirmation_release_execution_bridge_accepts_valid_bridge() -> None:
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

    bridge = ConfirmationReleaseExecutionBridge(
        bridge=source_bridge,
    )

    assert bridge.bridge is source_bridge


def test_confirmation_release_execution_bridge_has_identity() -> None:
    from src.research.reporting.confirmation_release_execution_bridge import (
        ConfirmationReleaseExecutionBridge,
    )
    from src.research.reporting.confirmation_execution_release_bridge import (
        ConfirmationExecutionReleaseBridge,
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

    assert bridge.release_execution_bridge_identity.startswith(
        "sha256:"
    )


def test_confirmation_release_execution_bridge_identity_changes_when_bridge_changes() -> None:
    from src.research.reporting.confirmation_release_execution_bridge import (
        ConfirmationReleaseExecutionBridge,
    )
    from src.research.reporting.confirmation_execution_release_bridge import (
        ConfirmationExecutionReleaseBridge,
    )

    first_source = ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    second_source = ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "9" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    first = ConfirmationReleaseExecutionBridge(
        bridge=first_source,
    )

    second = ConfirmationReleaseExecutionBridge(
        bridge=second_source,
    )

    assert (
        first.release_execution_bridge_identity
        != second.release_execution_bridge_identity
    )
