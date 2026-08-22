import importlib

import pytest


MODULE = (
    "src.research.reporting.confirmation_execution_release_bridge_verifier"
)


def test_confirmation_execution_release_bridge_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_execution_release_bridge_identity",
    )


def test_confirmation_execution_release_bridge_verifier_accepts_valid_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_execution_release_bridge"
    )

    verifier_module = importlib.import_module(MODULE)

    bridge = (
        identity_module.ConfirmationExecutionReleaseBridge(
            execution_package_identity="sha256:" + "1" * 64,
            execution_identity="sha256:" + "2" * 64,
            result_identity="sha256:" + "3" * 64,
            publication_result=("artifact.json",),
            release_identity="sha256:" + "4" * 64,
        )
    )

    verifier_module.verify_confirmation_execution_release_bridge_identity(
        bridge_identity=bridge.bridge_identity,
        execution_package_identity=(
            "sha256:" + "1" * 64
        ),
        execution_identity=(
            "sha256:" + "2" * 64
        ),
        result_identity=(
            "sha256:" + "3" * 64
        ),
        publication_result=("artifact.json",),
        release_identity=(
            "sha256:" + "4" * 64
        ),
    )


def test_confirmation_execution_release_bridge_verifier_rejects_identity_mutation() -> None:
    verifier_module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_execution_release_bridge_identity(
            bridge_identity="sha256:" + "9" * 64,
            execution_package_identity=(
                "sha256:" + "1" * 64
            ),
            execution_identity=(
                "sha256:" + "2" * 64
            ),
            result_identity=(
                "sha256:" + "3" * 64
            ),
            publication_result=("artifact.json",),
            release_identity=(
                "sha256:" + "4" * 64
            ),
        )
