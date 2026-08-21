from __future__ import annotations


def test_confirmation_execution_runner_builds_execution_package() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    calls = []

    class Runtime:
        def execute(self, **kwargs):
            return "execution-result"

    class PackageBuilder:
        def build(self, **kwargs):
            calls.append(
                (
                    "package",
                    kwargs["result"],
                )
            )
            return "execution-package"

    class Publication:
        def execute(self, value):
            calls.append(
                (
                    "publication",
                    value,
                )
            )
            return "publication-result"

    class Release:
        class authority:
            release_chain_identity = "sha256:" + "d" * 64

        def execute(self, value):
            calls.append(
                (
                    "release",
                    value,
                )
            )
            return "release-result"

    class Dependency:
        def execute(self, *args, **kwargs):
            return None

        def build(self, *args, **kwargs):
            return None

    class BridgeBuilder:
        def build(self, **kwargs):
            return kwargs["package"]


    class Adapter:
        def execute(self, *, bridge):
            return bridge


    runner = ConfirmationExecutionRunner(
        execution_runtime=Runtime(),
        publication_execution=Publication(),
        release_execution=Release(),
        execution_package_builder=PackageBuilder(),
        execution_boundary_builder=Dependency(),
        execution_release_bridge_builder=BridgeBuilder(),
        execution_release_adapter=Adapter(),
    )

    result = runner.run(
        request={
            "candidate_manifest_identity": (
                "sha256:" + "a" * 64
            ),
            "execution_contract_identity": (
                "sha256:" + "b" * 64
            ),
            "future_input_identity": (
                "sha256:" + "c" * 64
            ),
        }
    )

    assert result == "execution-package"

    assert calls == [
        (
            "package",
            "execution-result",
        ),
        (
            "publication",
            "execution-package",
        ),
    ]

    assert ("release", "execution-package") not in calls
