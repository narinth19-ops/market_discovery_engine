from __future__ import annotations


def test_confirmation_execution_release_adapter_exists() -> None:
    from src.research.reporting.confirmation_execution_release_adapter import (
        ConfirmationExecutionReleaseAdapter,
    )

    assert ConfirmationExecutionReleaseAdapter is not None


def test_confirmation_execution_release_adapter_executes_release() -> None:
    from src.research.reporting.confirmation_execution_release_adapter import (
        ConfirmationExecutionReleaseAdapter,
    )
    from src.research.reporting.confirmation_execution_release_bridge import (
        ConfirmationExecutionReleaseBridge,
    )
    from src.research.reporting.confirmation_release_execution_bridge import (
        ConfirmationReleaseExecutionBridge,
    )

    bridge = ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    class Release:
        def __init__(self):
            self.bridge = ConfirmationReleaseExecutionBridge(
                bridge=bridge,
            )

        def execute(self):
            return "released"

    adapter = ConfirmationExecutionReleaseAdapter(
        release_execution=Release(),
    )

    result = adapter.execute(
        bridge=bridge,
    )

    assert result == "released"


def test_confirmation_execution_release_adapter_rejects_invalid_release_execution() -> None:
    from src.research.reporting.confirmation_execution_release_adapter import (
        ConfirmationExecutionReleaseAdapter,
    )

    try:
        ConfirmationExecutionReleaseAdapter(
            release_execution=object(),
        )
    except TypeError:
        return

    raise AssertionError(
        "adapter must reject invalid release execution"
    )


def test_confirmation_execution_release_adapter_rejects_invalid_bridge() -> None:
    from src.research.reporting.confirmation_execution_release_adapter import (
        ConfirmationExecutionReleaseAdapter,
    )

    class Release:
        def execute(self):
            return "released"

    adapter = ConfirmationExecutionReleaseAdapter(
        release_execution=Release(),
    )

    try:
        adapter.execute(
            bridge=object(),
        )
    except TypeError:
        return

    raise AssertionError(
        "adapter must reject invalid bridge"
    )
