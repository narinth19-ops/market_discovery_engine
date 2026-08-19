from __future__ import annotations

import pytest


class _Dependency:
    def execute(self, *args, **kwargs):
        return None


def test_confirmation_execution_runner_requires_boundary_builder() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    with pytest.raises(TypeError):
        ConfirmationExecutionRunner(
            execution_runtime=_Dependency(),
            publication_execution=_Dependency(),
            release_execution=_Dependency(),
            execution_package_builder=_Dependency(),
            execution_release_bridge_builder=_Dependency(),
            execution_release_adapter=_Dependency(),
        )


def test_confirmation_execution_runner_accepts_boundary_builder() -> None:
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

    assert runner.execution_boundary_builder is not None
