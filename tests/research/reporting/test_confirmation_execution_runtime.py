from __future__ import annotations

import importlib
import pytest


MODULE = (
    "src.research.reporting.confirmation_execution_runtime"
)


def test_confirmation_execution_runtime_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationExecutionRuntime",
    )


def test_confirmation_execution_runtime_creates_result() -> None:
    module = importlib.import_module(MODULE)

    runtime = module.ConfirmationExecutionRuntime()

    result = runtime.execute(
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

    assert hasattr(
        result,
        "result_identity",
    )


def test_confirmation_execution_runtime_result_identity_changes_when_input_changes() -> None:
    module = importlib.import_module(MODULE)

    runtime = module.ConfirmationExecutionRuntime()

    first = runtime.execute(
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

    changed = runtime.execute(
        candidate_manifest_identity=(
            "sha256:" + "d" * 64
        ),
        execution_contract_identity=(
            "sha256:" + "b" * 64
        ),
        future_input_identity=(
            "sha256:" + "c" * 64
        ),
    )

    assert (
        first.result_identity
        != changed.result_identity
    )


def test_confirmation_execution_runtime_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    runtime = module.ConfirmationExecutionRuntime()

    first = runtime.execute(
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

    second = runtime.execute(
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

    assert (
        first.result_identity
        == second.result_identity
    )


def test_confirmation_execution_runtime_has_no_mutation_of_inputs() -> None:
    module = importlib.import_module(MODULE)

    runtime = module.ConfirmationExecutionRuntime()

    candidate = "sha256:" + "a" * 64
    contract = "sha256:" + "b" * 64
    future = "sha256:" + "c" * 64

    runtime.execute(
        candidate_manifest_identity=candidate,
        execution_contract_identity=contract,
        future_input_identity=future,
    )

    assert candidate == "sha256:" + "a" * 64
    assert contract == "sha256:" + "b" * 64
    assert future == "sha256:" + "c" * 64


def test_confirmation_execution_runtime_exposes_execution_identity() -> None:
    module = importlib.import_module(MODULE)

    runtime = module.ConfirmationExecutionRuntime()

    result = runtime.execute(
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

    assert hasattr(
        result,
        "execution_identity",
    )

    assert result.execution_identity.startswith(
        "sha256:"
    )


def test_confirmation_execution_runtime_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    runtime = module.ConfirmationExecutionRuntime()

    with pytest.raises(ValueError):
        runtime.execute(
            candidate_manifest_identity="invalid",
            execution_contract_identity=(
                "sha256:" + "b" * 64
            ),
            future_input_identity=(
                "sha256:" + "c" * 64
            ),
        )
