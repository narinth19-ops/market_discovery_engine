import importlib
import pytest


MODULE = (
    "src.research.reporting."
    "confirmation_execution_identity_verifier"
)


def test_confirmation_execution_identity_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_execution_identity",
    )


def test_confirmation_execution_identity_verifier_accepts_valid_identity() -> None:
    module = importlib.import_module(MODULE)

    identity = (
        module.compute_confirmation_execution_identity(
            candidate_manifest_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            execution_contract_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
    )

    assert (
        module.verify_confirmation_execution_identity(
            identity=identity,
            candidate_manifest_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            execution_contract_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
        == identity
    )


def test_confirmation_execution_identity_verifier_rejects_mutation() -> None:
    module = importlib.import_module(MODULE)

    try:
        module.verify_confirmation_execution_identity(
            identity=(
                "sha256:"
                "dddddddddddddddddddddddddddddddd"
                "dddddddddddddddddddddddddddddddd"
            ),
            candidate_manifest_identity=(
                "sha256:"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
                "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            ),
            execution_contract_identity=(
                "sha256:"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
                "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            ),
        )
    except ValueError:
        return

    raise AssertionError(
        "mutated execution identity must be rejected"
    )


def test_confirmation_execution_identity_verifier_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        module.verify_confirmation_execution_identity(
            identity="invalid",
            candidate_manifest_identity=(
                "sha256:" + "a" * 64
            ),
            execution_contract_identity=(
                "sha256:" + "b" * 64
            ),
        )


def test_confirmation_execution_identity_verifier_rejects_invalid_input_identity() -> None:
    module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        module.verify_confirmation_execution_identity(
            identity=(
                "sha256:" + "c" * 64
            ),
            candidate_manifest_identity="invalid",
            execution_contract_identity=(
                "sha256:" + "b" * 64
            ),
        )
