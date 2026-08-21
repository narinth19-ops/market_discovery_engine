from __future__ import annotations



class Dependency:
    def execute(self, *args, **kwargs):
        return "execution-result"

    def build(self, *args, **kwargs):
        return (
            kwargs.get(
                "result",
                kwargs.get(
                    "execution_result",
                    None,
                ),
            )
        )

class _FakeDependency:
    def execute(self, *args, **kwargs):
        return None

    def build(self, *args, **kwargs):
        return (
            kwargs.get(
                "result",
                kwargs.get(
                    "execution_result",
                    None,
                ),
            )
        )


class _FakeBridgeBuilder:
    def build(self, **kwargs):
        return kwargs["package"]


class _FakeReleaseAdapter:
    def execute(self, *, bridge):
        return bridge


class _FakeRuntime:
    def execute(self, **kwargs):
        return "execution-result"


class _FakePublicationExecution:
    def execute(self, value):
        return f"publication:{value}"


class _FakeReleaseExecution:
    class authority:
        release_chain_identity = "sha256:" + "4" * 64

    def execute(self, *, bridge):
        return f"release:{value}"


def test_confirmation_execution_runner_runs_full_flow() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    runner = ConfirmationExecutionRunner(
        execution_runtime=_FakeRuntime(),
        publication_execution=_FakePublicationExecution(),
        release_execution=_FakeReleaseExecution(),
        execution_package_builder=_FakeDependency(),
        execution_boundary_builder=_FakeDependency(),
        execution_release_bridge_builder=_FakeBridgeBuilder(),
        execution_release_adapter=_FakeReleaseAdapter(),
    )

    result = runner.run(
        request={
            "candidate_manifest_identity": "sha256:" + "1" * 64,
            "execution_contract_identity": "sha256:" + "2" * 64,
            "future_input_identity": "sha256:" + "3" * 64,
        }
    )

    assert result == "execution-result"
