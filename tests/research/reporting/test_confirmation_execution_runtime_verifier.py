from __future__ import annotations

import importlib
import pytest


RUNTIME_MODULE = (
    "src.research.reporting.confirmation_execution_runtime"
)

VERIFIER_MODULE = (
    "src.research.reporting.confirmation_execution_runtime_verifier"
)


def _result():
    module = importlib.import_module(
        RUNTIME_MODULE
    )

    return module.ConfirmationExecutionRuntime().execute(
        candidate_manifest_identity=(
            "sha256:" + "a" * 64
        ),
        execution_contract_identity=(
            "sha256:" + "b" * 64
        ),
        future_input_identity=(
            "sha256:" + "c" * 64
        ),
    )


def test_confirmation_execution_runtime_verifier_exists() -> None:
    module = importlib.import_module(
        VERIFIER_MODULE
    )

    assert hasattr(
        module,
        "verify_confirmation_execution_result",
    )


def test_confirmation_execution_runtime_verifier_accepts_valid_result() -> None:
    module = importlib.import_module(
        VERIFIER_MODULE
    )

    module.verify_confirmation_execution_result(
        _result()
    )


def test_confirmation_execution_runtime_verifier_rejects_identity_mutation() -> None:
    module = importlib.import_module(
        VERIFIER_MODULE
    )

    result = _result()

    object.__setattr__(
        result,
        "result_identity",
        "sha256:" + "f" * 64,
    )

    with pytest.raises(
        ValueError
    ):
        module.verify_confirmation_execution_result(
            result
        )


def test_confirmation_execution_runtime_verifier_rejects_execution_identity_mutation() -> None:
    module = importlib.import_module(
        VERIFIER_MODULE
    )

    result = _result()

    object.__setattr__(
        result,
        "execution_identity",
        "sha256:" + "e" * 64,
    )

    with pytest.raises(
        ValueError
    ):
        module.verify_confirmation_execution_result(
            result
        )
