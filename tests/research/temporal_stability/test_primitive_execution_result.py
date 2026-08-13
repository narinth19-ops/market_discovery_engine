from __future__ import annotations

from dataclasses import FrozenInstanceError, fields
import importlib

import pytest

from src.research.temporal_stability.execution_values import IntegerValue
from src.research.temporal_stability.primitive_contract_domain import PrimitiveId


MODULE = "src.research.temporal_stability.primitive_execution_result"
PUBLIC_API = ("PrimitiveExecutionResult",)
FIELDS = (
    "primitive_id",
    "output",
    "registry_version",
    "registry_authority_identity",
    "dispatch_identity",
    "contract_identity",
)
IDENTITY = "sha256:" + "1" * 64


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.6 primitive execution result boundary is missing: {error}")


def _result(**changes: object):
    values = {
        "primitive_id": PrimitiveId.INTEGER_ADD,
        "output": IntegerValue(5),
        "registry_version": 1,
        "registry_authority_identity": IDENTITY,
        "dispatch_identity": IDENTITY,
        "contract_identity": IDENTITY,
    }
    values.update(changes)
    return _module().PrimitiveExecutionResult(**values)


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_result_is_frozen_with_exact_fields() -> None:
    result = _result()

    assert tuple(field.name for field in fields(result)) == FIELDS
    with pytest.raises(FrozenInstanceError):
        result.output = IntegerValue(6)


@pytest.mark.parametrize(
    "changes,error_type",
    (
        ({"primitive_id": "INTEGER_ADD"}, TypeError),
        ({"registry_version": True}, ValueError),
        ({"registry_version": 0}, ValueError),
        ({"registry_authority_identity": "sha256:bad"}, ValueError),
        ({"dispatch_identity": ""}, ValueError),
        ({"contract_identity": ""}, ValueError),
        ({"output": []}, TypeError),
    ),
)
def test_result_rejects_invalid_boundary_values(
    changes: dict[str, object],
    error_type: type[Exception],
) -> None:
    with pytest.raises(error_type):
        _result(**changes)


def test_result_owns_output_without_becoming_raw_output() -> None:
    output = IntegerValue(5)
    result = _result(output=output)

    assert result.output == output
    assert result != output
