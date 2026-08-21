from __future__ import annotations


class Dependency:
    def execute(self, *args, **kwargs):
        return None

    def build(self, *args, **kwargs):
        return None


def test_confirmation_execution_runner_full_flow() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    calls = []

    class Runtime:
        def execute(self, **kwargs):
            calls.append("runtime")
            return "runtime-result"

    class Publication:
        def execute(self, value):
            calls.append("publication")
            return "publication-result"

    class Release:
        class authority:
            release_chain_identity = "sha256:" + "4" * 64

        def execute(self, value):
            calls.append("release")
            return "release-result"

    class BridgeBuilder:
        def build(self, **kwargs):
            calls.append("bridge")
            return "execution-bridge"

    class Adapter:
        def execute(
            self,
            *,
            bridge,
        ):
            calls.append("adapter")
            return "adapter-release-result"

    runner = ConfirmationExecutionRunner(
        execution_runtime=Runtime(),
        publication_execution=Publication(),
        release_execution=Release(),
        execution_package_builder=Dependency(),
        execution_boundary_builder=Dependency(),
        execution_release_bridge_builder=BridgeBuilder(),
        execution_release_adapter=Adapter(),
    )

    result = runner.run(
        request={
            "candidate_manifest_identity": "sha256:" + "1" * 64,
            "execution_contract_identity": "sha256:" + "2" * 64,
            "future_input_identity": "sha256:" + "3" * 64,
        }
    )

    assert result == "adapter-release-result"

    assert "runtime" in calls
    assert "publication" in calls
    assert "bridge" in calls
    assert "adapter" in calls
    assert "release" not in calls
