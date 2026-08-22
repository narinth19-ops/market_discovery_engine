from __future__ import annotations


def test_confirmation_execution_runner_delegates_release_execution_only_through_adapter() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    calls = []

    class Runtime:
        def execute(self, **kwargs):
            return "execution-result"

    class PackageBuilder:
        def build(self, **kwargs):
            return "execution-package"

    class BridgeBuilder:
        def build(self, **kwargs):
            return "execution-bridge"

    class Adapter:
        def execute(
            self,
            *,
            bridge,
        ):
            calls.append(
                (
                    "adapter",
                    bridge,
                )
            )
            return "adapted-release"

    class Publication:
        def execute(self, value):
            return ("artifact.json",)

    class Release:
        class authority:
            release_chain_identity = "sha256:" + "4" * 64

        def execute(self, value):
            calls.append(
                (
                    "release",
                    value,
                )
            )
            return "released"

    runner = ConfirmationExecutionRunner(
        execution_runtime=Runtime(),
        publication_execution=Publication(),
        release_execution=Release(),
        execution_package_builder=PackageBuilder(),
        execution_boundary_builder=PackageBuilder(),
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

    assert result == "adapted-release"

    assert calls == [
        (
            "adapter",
            "execution-bridge",
        )
    ]
