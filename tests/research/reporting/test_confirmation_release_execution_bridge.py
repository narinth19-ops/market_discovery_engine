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
        release_identity="sha256:" + "4" * 64,
    )

    bridge = ConfirmationReleaseExecutionBridge(
        bridge=source_bridge,
    )

    assert bridge.bridge is source_bridge
