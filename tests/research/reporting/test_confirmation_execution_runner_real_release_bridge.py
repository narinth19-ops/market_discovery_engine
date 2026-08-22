from __future__ import annotations


def test_runner_composes_with_real_release_bridge_builder() -> None:
    from src.research.reporting.confirmation_execution_package import (
        ConfirmationExecutionPackage,
    )
    from src.research.reporting.confirmation_execution_release_bridge import (
        ConfirmationExecutionReleaseBridge,
    )
    from src.research.reporting.confirmation_execution_release_bridge_builder import (
        ConfirmationExecutionReleaseBridgeBuilder,
    )
    from src.research.reporting.confirmation_execution_runner import (
        ConfirmationExecutionRunner,
    )
    from src.research.reporting.confirmation_release_authority import (
        ConfirmationReleaseAuthority,
    )
    from src.research.reporting.confirmation_release_execution import (
        ConfirmationReleaseExecution,
    )
    from src.research.reporting.confirmation_release_package import (
        ConfirmationReleasePackage,
    )
    from src.research.reporting.confirmation_release_promotion import (
        ConfirmationReleasePromotion,
    )

    package = ConfirmationExecutionPackage(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        execution_identity="sha256:" + "3" * 64,
        future_input_identity="sha256:" + "4" * 64,
        execution_boundary_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )
    release_identity = "sha256:" + "7" * 64
    release_execution = ConfirmationReleaseExecution(
        authority=ConfirmationReleaseAuthority(
            publication_chain_identity="sha256:" + "8" * 64,
            release_chain_identity=release_identity,
            publication_package_identity="sha256:" + "9" * 64,
        ),
        promotion=ConfirmationReleasePromotion(
            package=ConfirmationReleasePackage(
                release_execution_bridge_identity="sha256:" + "a" * 64,
                release_identity=release_identity,
                release_attestation_identity="sha256:" + "b" * 64,
                publication_identity="sha256:" + "c" * 64,
                result_identity="sha256:" + "d" * 64,
            ),
            ),
    )

    class Runtime:
        def execute(self, **kwargs):
            return object()

    class BoundaryBuilder:
        def build(self, **kwargs):
            return object()

    class PackageBuilder:
        def build(self, **kwargs):
            return package

    class Publication:
        def execute(self, value):
            return ("artifact.json",)

    class Adapter:
        def execute(self, *, bridge):
            return bridge

    bridge = ConfirmationExecutionRunner(
        execution_runtime=Runtime(),
        publication_execution=Publication(),
        release_execution=release_execution,
        execution_package_builder=PackageBuilder(),
        execution_boundary_builder=BoundaryBuilder(),
        execution_release_bridge_builder=(
            ConfirmationExecutionReleaseBridgeBuilder()
        ),
        execution_release_adapter=Adapter(),
    ).run(
        request={
            "candidate_manifest_identity": "sha256:" + "1" * 64,
            "execution_contract_identity": "sha256:" + "2" * 64,
            "future_input_identity": "sha256:" + "4" * 64,
        }
    )

    assert isinstance(bridge, ConfirmationExecutionReleaseBridge)
    assert bridge.execution_package_identity == package.package_identity
    assert bridge.release_identity == release_identity
