from __future__ import annotations

import importlib

import pytest


MODULE = (
    "src.research.temporal_stability."
    "primitive_execution_contract"
)

EXPECTED_SEQUENCE = (
    "BINDING_VALIDATED",
    "DISPATCH_VALIDATED",
    "CONTRACT_RESOLVED",
    "INPUT_VALIDATED",
    "IMPLEMENTATION_RESOLVED",
    "HANDLER_EXECUTED",
    "OUTPUT_VALIDATED",
    "RESULT_CREATED",
    "AUDIT_CREATED",
)


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(
            f"execution contract boundary is missing: {error}"
        )


def test_execution_contract_public_boundary_exists() -> None:
    module = _module()

    assert module.__all__ == (
        "EXECUTION_VALIDATION_STAGE_SEQUENCE",
    )


def test_execution_validation_stage_sequence_is_canonical() -> None:
    module = _module()

    assert type(
        module.EXECUTION_VALIDATION_STAGE_SEQUENCE
    ) is tuple

    assert (
        module.EXECUTION_VALIDATION_STAGE_SEQUENCE
        == EXPECTED_SEQUENCE
    )
