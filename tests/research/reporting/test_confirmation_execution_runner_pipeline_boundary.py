from __future__ import annotations


def test_confirmation_execution_runner_accepts_pipeline_boundaries() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    class Dependency:
        def execute(self, *args, **kwargs):
            return None

        def build(self, *args, **kwargs):
            return None

    runner = ConfirmationExecutionRunner(
        execution_runtime=Dependency(),
        publication_execution=Dependency(),
        release_execution=Dependency(),
        execution_package_builder=Dependency(),
        execution_boundary_builder=Dependency(),
        execution_release_bridge_builder=Dependency(),
        execution_release_adapter=Dependency(),
    )

    assert runner is not None
