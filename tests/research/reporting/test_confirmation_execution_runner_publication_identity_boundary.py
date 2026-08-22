from __future__ import annotations


def test_confirmation_execution_runner_preserves_publication_result_into_release_bridge() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    calls = []

    class Runtime:
        def execute(self, **kwargs):
            return "execution-result"

    class BoundaryBuilder:
        def build(self, **kwargs):
            return "execution-boundary"

    class PackageBuilder:
        def build(self, **kwargs):
            return "execution-package"

    class Publication:
        def execute(self, value):
            calls.append(
                ("publication", value)
            )
            return ("artifact.json",)

    class Release:
        class authority:
            release_chain_identity = "sha256:" + "4" * 64

        def execute(self, *args, **kwargs):
            return "release-result"

    class BridgeBuilder:
        def build(self, **kwargs):
            calls.append(
                (
                    "bridge",
                    kwargs,
                )
            )
            return "bridge"

    class Adapter:
        def execute(self, *, bridge):
            return bridge

    runner = ConfirmationExecutionRunner(
        execution_runtime=Runtime(),
        publication_execution=Publication(),
        release_execution=Release(),
        execution_package_builder=PackageBuilder(),
        execution_boundary_builder=BoundaryBuilder(),
        execution_release_bridge_builder=BridgeBuilder(),
        execution_release_adapter=Adapter(),
    )

    runner.run(
        request={
            "candidate_manifest_identity": "sha256:" + "1" * 64,
            "execution_contract_identity": "sha256:" + "2" * 64,
            "future_input_identity": "sha256:" + "3" * 64,
        }
    )

    bridge_kwargs = calls[1][1]

    assert (
        bridge_kwargs["publication_result"]
        == ("artifact.json",)
    )
