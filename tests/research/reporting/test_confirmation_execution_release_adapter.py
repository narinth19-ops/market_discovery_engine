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

    class Release:
        def execute(self):
            return "released"

    class Bridge:
        release_identity = "sha256:" + "1" * 64

    adapter = ConfirmationExecutionReleaseAdapter(
        release_execution=Release(),
    )

    result = adapter.execute(
        bridge=Bridge(),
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
