from __future__ import annotations


def test_confirmation_execution_release_bridge_builder_exists() -> None:
    from src.research.reporting.confirmation_execution_release_bridge_builder import (
        ConfirmationExecutionReleaseBridgeBuilder,
    )

    assert ConfirmationExecutionReleaseBridgeBuilder is not None


def test_confirmation_execution_release_bridge_builder_builds_bridge() -> None:
    from src.research.reporting.confirmation_execution_package import (
        ConfirmationExecutionPackage,
    )
    from src.research.reporting.confirmation_execution_release_bridge import (
        ConfirmationExecutionReleaseBridge,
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

    bridge = ConfirmationExecutionReleaseBridgeBuilder().build(
        package=package,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "7" * 64,
    )

    assert isinstance(
        bridge,
        ConfirmationExecutionReleaseBridge,
    )

    assert bridge.execution_package_identity == (
        package.package_identity
    )

    assert bridge.execution_identity == (
        package.execution_identity
    )


def test_confirmation_execution_release_bridge_builder_rejects_invalid_package() -> None:
    from src.research.reporting.confirmation_execution_release_bridge_builder import (
        ConfirmationExecutionReleaseBridgeBuilder,
    )

    try:
        ConfirmationExecutionReleaseBridgeBuilder().build(
            package=object(),
            publication_result=("artifact.json",),
            release_identity="sha256:" + "7" * 64,
        )
    except TypeError:
        return

    raise AssertionError(
        "builder must reject invalid package"
    )


def test_confirmation_execution_release_bridge_builder_rejects_invalid_release_identity() -> None:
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

    try:
        ConfirmationExecutionReleaseBridgeBuilder().build(
            package=package,
            publication_result=("artifact.json",),
            release_identity=object(),
        )
    except TypeError:
        return

    raise AssertionError(
        "builder must reject invalid release identity"
    )


def test_confirmation_execution_release_bridge_builder_rejects_malformed_release_identity() -> None:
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

    try:
        ConfirmationExecutionReleaseBridgeBuilder().build(
            package=package,
            publication_result=("artifact.json",),
            release_identity="invalid",
        )
    except ValueError:
        return

    raise AssertionError(
        "builder must reject malformed release identity"
    )
