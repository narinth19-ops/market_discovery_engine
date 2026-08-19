from __future__ import annotations


class _Dependency:
    def execute(self, *args, **kwargs):
        return None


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
        execution_runtime=_Dependency(),
        publication_execution=_Dependency(),
        release_execution=_Dependency(),
        execution_package_builder=_Dependency(),
        execution_boundary_builder=_Dependency(),
        execution_release_bridge_builder=_Dependency(),
        execution_release_adapter=_Dependency(),
    )

    assert runner.execution_runtime is not None
    assert runner.publication_execution is not None
    assert runner.release_execution is not None
