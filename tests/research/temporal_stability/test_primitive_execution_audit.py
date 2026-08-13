from __future__ import annotations

from dataclasses import FrozenInstanceError, fields
import importlib

import pytest

from src.research.temporal_stability.primitive_contract_domain import (
    PrimitiveId,
)


MODULE = "src.research.temporal_stability.primitive_execution_audit"
PUBLIC_API = ("PrimitiveExecutionAudit",)
FIELDS = (
    "primitive_id",
    "registry_authority_identity",
    "dispatch_identity",
    "contract_identity",
    "input_validation_completed",
    "output_validation_completed",
)
IDENTITY = "sha256:" + "1" * 64


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.7 primitive execution audit boundary is missing: {error}")


def _audit(**changes: object):
    values = {
        "primitive_id": PrimitiveId.INTEGER_ADD,
        "registry_authority_identity": IDENTITY,
        "dispatch_identity": IDENTITY,
        "contract_identity": IDENTITY,
        "input_validation_completed": True,
        "output_validation_completed": True,
    }
    values.update(changes)
    return _module().PrimitiveExecutionAudit(**values)


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_audit_is_frozen_with_exact_fields() -> None:
    audit = _audit()

    assert tuple(field.name for field in fields(audit)) == FIELDS
    with pytest.raises(FrozenInstanceError):
        audit.output_validation_completed = False


@pytest.mark.parametrize(
    "changes,error_type",
    (
        ({"primitive_id": "INTEGER_ADD"}, TypeError),
        ({"registry_authority_identity": "sha256:bad"}, ValueError),
        ({"dispatch_identity": ""}, ValueError),
        ({"contract_identity": "sha256:" + "A" * 64}, ValueError),
        ({"input_validation_completed": 1}, TypeError),
        ({"output_validation_completed": None}, TypeError),
    ),
)
def test_audit_rejects_invalid_boundary_values(
    changes: dict[str, object],
    error_type: type[Exception],
) -> None:
    with pytest.raises(error_type):
        _audit(**changes)


def test_audit_is_independent_from_authority_and_result_carriers() -> None:
    audit_module = _module()
    result_module = importlib.import_module(
        "src.research.temporal_stability.primitive_execution_result"
    )
    domain_module = importlib.import_module(
        "src.research.temporal_stability.primitive_contract_domain"
    )
    dispatch_module = importlib.import_module(
        "src.research.temporal_stability.primitive_runtime_dispatch"
    )
    audit = _audit()

    assert type(audit) is audit_module.PrimitiveExecutionAudit
    assert not isinstance(audit, result_module.PrimitiveExecutionResult)
    assert not isinstance(audit, domain_module.PrimitiveContract)
    assert not isinstance(audit, dispatch_module.RuntimeDispatchRegistry)
