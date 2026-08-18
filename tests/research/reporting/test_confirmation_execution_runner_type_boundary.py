from __future__ import annotations


def test_confirmation_execution_runner_rejects_invalid_execution_boundary_types() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    try:
        ConfirmationExecutionRunner(
            execution_runtime=object(),
            publication_execution=object(),
            release_execution=object(),
        )
    except TypeError:
        return

    raise AssertionError(
        "runner must reject invalid execution boundary types"
    )
