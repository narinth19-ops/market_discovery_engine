import importlib

import pytest


MODULE = (
    "src.research.reporting.confirmation_execution_release_bridge"
)


def test_confirmation_execution_release_bridge_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationExecutionReleaseBridge",
    )


def test_confirmation_execution_release_bridge_binds_execution_inputs() -> None:
    module = importlib.import_module(MODULE)

    bridge = module.ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    assert bridge.execution_package_identity == (
        "sha256:" + "1" * 64
    )

    assert bridge.execution_identity == (
        "sha256:" + "2" * 64
    )

    assert bridge.result_identity == (
        "sha256:" + "3" * 64
    )

    assert bridge.release_identity == (
        "sha256:" + "4" * 64
    )


def test_confirmation_execution_release_bridge_identity_changes_when_execution_package_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "1" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    changed = module.ConfirmationExecutionReleaseBridge(
        execution_package_identity="sha256:" + "9" * 64,
        execution_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "3" * 64,
        publication_result=("artifact.json",),
        release_identity="sha256:" + "4" * 64,
    )

    assert first.bridge_identity != (
        changed.bridge_identity
    )


def test_confirmation_execution_release_bridge_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        module.ConfirmationExecutionReleaseBridge(
            execution_package_identity="invalid",
            execution_identity="sha256:" + "2" * 64,
            result_identity="sha256:" + "3" * 64,
            publication_result=("artifact.json",),
            release_identity="sha256:" + "4" * 64,
        )
