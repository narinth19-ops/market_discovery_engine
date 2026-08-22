from __future__ import annotations


def test_confirmation_execution_release_bridge_preserves_publication_result() -> None:
    from src.research.reporting.confirmation_execution_package import (
        ConfirmationExecutionPackage,
    )
    from src.research.reporting.confirmation_execution_release_bridge_builder import (
        ConfirmationExecutionReleaseBridgeBuilder,
    )

    package = ConfirmationExecutionPackage(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        execution_identity="sha256:" + "3" * 64,
        future_input_identity="sha256:" + "4" * 64,
        execution_boundary_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    bridge = (
        ConfirmationExecutionReleaseBridgeBuilder().build(
            package=package,
            publication_result=("artifact.json",),
            release_identity="sha256:" + "7" * 64,
        )
    )

    assert bridge.publication_result == (
        ("artifact.json",)
    )
