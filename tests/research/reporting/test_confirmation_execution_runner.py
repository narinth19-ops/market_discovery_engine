from __future__ import annotations


def test_confirmation_execution_runner_exists() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    assert ConfirmationExecutionRunner is not None


def test_confirmation_execution_runner_requires_dependencies() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    try:
        ConfirmationExecutionRunner(
            execution_runtime=None,
            publication_execution=object(),
            release_execution=object(),
        )
    except TypeError:
        return

    raise AssertionError(
        "confirmation execution runner must require dependencies"
    )


def test_confirmation_execution_runner_accepts_dependencies() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    runner = ConfirmationExecutionRunner(
        execution_runtime=object(),
        publication_execution=object(),
        release_execution=object(),
    )

    assert runner.execution_runtime is not None
    assert runner.publication_execution is not None
    assert runner.release_execution is not None
