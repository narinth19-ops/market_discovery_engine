from __future__ import annotations


class Dependency:
    def execute(self, *args, **kwargs):
        return None

    def build(self, *args, **kwargs):
        return None


def _build_runner():
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    class Runtime:
        def execute(self, **kwargs):
            return "runtime-result"

    class Publication:
        def execute(self, value):
            return "publication-result"

    class Release:
        def execute(self, value):
            return "release-result"

    return ConfirmationExecutionRunner(
        execution_runtime=Runtime(),
        publication_execution=Publication(),
        release_execution=Release(),
        execution_package_builder=Dependency(),
        execution_boundary_builder=Dependency(),
        execution_release_bridge_builder=Dependency(),
        execution_release_adapter=Dependency(),
    )


def test_confirmation_execution_runner_run_requires_request() -> None:
    runner = _build_runner()

    try:
        runner.run()
    except TypeError:
        return

    raise AssertionError(
        "runner.run must require execution request"
    )
