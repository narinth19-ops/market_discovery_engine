from __future__ import annotations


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
