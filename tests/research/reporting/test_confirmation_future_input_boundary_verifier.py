import importlib

import pytest


IDENTITY_MODULE = (
    "src.research.reporting.confirmation_future_input_boundary"
)

VERIFIER_MODULE = (
    "src.research.reporting.confirmation_future_input_boundary_verifier"
)


def test_confirmation_future_input_boundary_verifier_exists() -> None:
    module = importlib.import_module(
        VERIFIER_MODULE
    )

    assert hasattr(
        module,
        "verify_confirmation_future_input_identity",
    )


def test_confirmation_future_input_boundary_verifier_accepts_valid_identity() -> None:
    identity_module = importlib.import_module(
        IDENTITY_MODULE
    )
    verifier_module = importlib.import_module(
        VERIFIER_MODULE
    )

    identity = (
        identity_module.compute_confirmation_future_input_identity(
            future_manifest_identity="sha256:" + "1" * 64,
            source_identity="sha256:" + "2" * 64,
        )
    )

    assert verifier_module.verify_confirmation_future_input_identity(
        identity=identity,
        future_manifest_identity="sha256:" + "1" * 64,
        source_identity="sha256:" + "2" * 64,
    ) == identity


def test_confirmation_future_input_boundary_verifier_rejects_identity_mutation() -> None:
    verifier_module = importlib.import_module(
        VERIFIER_MODULE
    )

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_future_input_identity(
            identity="sha256:" + "9" * 64,
            future_manifest_identity="sha256:" + "1" * 64,
            source_identity="sha256:" + "2" * 64,
        )
