from __future__ import annotations


class _FakeRuntime:
    def run(self):
        return "execution-result"


class _FakePublicationExecution:
    def execute(self, value):
        return f"publication:{value}"


class _FakeReleaseExecution:
    def execute(self, value):
        return f"release:{value}"


def test_confirmation_execution_runner_runs_full_flow() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    runner = ConfirmationExecutionRunner(
        execution_runtime=_FakeRuntime(),
        publication_execution=_FakePublicationExecution(),
        release_execution=_FakeReleaseExecution(),
    )

    result = runner.run()

    assert result == "release:publication:execution-result"
