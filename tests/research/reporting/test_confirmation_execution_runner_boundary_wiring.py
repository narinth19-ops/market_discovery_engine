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


def test_confirmation_execution_runner_builds_boundary_before_package() -> None:
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )

    calls = []

    class Runtime:
        def execute(self, **kwargs):
            return "execution-result"

    class BoundaryBuilder:
        def build(self, *, result):
            calls.append(("boundary", result))
            return "execution-boundary"

    class PackageBuilder:
        def build(self, *, result, boundary):
            calls.append(
                (
                    "package",
                    result,
                    boundary,
                )
            )
            return "execution-package"

    class Passthrough:
        class authority:
            release_chain_identity = "sha256:" + "4" * 64

        def execute(self, *args, **kwargs):
            return "ok"

    class BridgeBuilder:
        def build(self, **kwargs):
            return "execution-release-bridge"

    runner = ConfirmationExecutionRunner(
        execution_runtime=Runtime(),
        publication_execution=Passthrough(),
        release_execution=Passthrough(),
        execution_package_builder=PackageBuilder(),
        execution_boundary_builder=BoundaryBuilder(),
        execution_release_bridge_builder=BridgeBuilder(),
        execution_release_adapter=Passthrough(),
    )

    runner.run(
        request={
            "candidate_manifest_identity": "sha256:" + "1" * 64,
            "execution_contract_identity": "sha256:" + "2" * 64,
            "future_input_identity": "sha256:" + "3" * 64,
        }
    )

    assert calls == [
        (
            "boundary",
            "execution-result",
        ),
        (
            "package",
            "execution-result",
            "execution-boundary",
        ),
    ]
