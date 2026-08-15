from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, replace
import importlib

import pytest

from src.research.temporal_stability.execution_values import IntegerValue
from src.research.temporal_stability.primitive_contract_domain import PrimitiveId
from src.research.temporal_stability.primitive_execution_audit import (
    PrimitiveExecutionAudit,
)
from src.research.temporal_stability.primitive_execution_result import (
    PrimitiveExecutionResult,
)
from src.research.temporal_stability.primitive_execution_identity import (
    get_execution_carrier_identity,
    get_execution_output_identity,
    get_execution_trace_identity,
)
from src.research.temporal_stability.primitive_execution_trace import (
    PrimitiveExecutionTrace,
    EXECUTION_VALIDATION_STAGE_SEQUENCE,
)


MODULE = "src.research.temporal_stability.primitive_execution_evidence"
PUBLIC_API = ("PrimitiveExecutionEvidencePackage",)
FIELDS = ("result", "audit", "trace", "package_identity")
IDENTITIES = tuple("sha256:" + str(value) * 64 for value in range(1, 8))


def _module():
    try:
        return importlib.import_module(MODULE)
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.9 execution evidence boundary is missing: {error}")


def _carriers() -> tuple[
    PrimitiveExecutionResult,
    PrimitiveExecutionAudit,
    PrimitiveExecutionTrace,
]:
    registry, dispatch, contract, implementation = IDENTITIES[:4]
    result = PrimitiveExecutionResult(
        primitive_id=PrimitiveId.INTEGER_ADD,
        output=IntegerValue(5),
        registry_version=1,
        registry_authority_identity=registry,
        dispatch_identity=dispatch,
        contract_identity=contract,
    )
    audit = PrimitiveExecutionAudit(
        primitive_id=PrimitiveId.INTEGER_ADD,
        registry_authority_identity=registry,
        dispatch_identity=dispatch,
        contract_identity=contract,
        input_validation_completed=True,
        output_validation_completed=True,
    )
    facts = {
        "primitive_id": PrimitiveId.INTEGER_ADD,
        "input_identity": IDENTITIES[4],
        "output_identity": get_execution_output_identity(
            PrimitiveId.INTEGER_ADD,
            result.output,
        ),
        "contract_identity": contract,
        "dispatch_identity": dispatch,
        "implementation_identity": implementation,
        "result_identity": get_execution_carrier_identity(result),
        "audit_identity": get_execution_carrier_identity(audit),
        "validation_stage_sequence": EXECUTION_VALIDATION_STAGE_SEQUENCE,
    }
    trace = PrimitiveExecutionTrace(
        **facts,
        trace_identity=get_execution_trace_identity(**facts),
    )
    return result, audit, trace


def _package(**changes: object):
    module = _module()
    result, audit, trace = _carriers()
    values = {"result": result, "audit": audit, "trace": trace}
    values.update(changes)
    identity = module.get_execution_package_identity(
        result=values["result"],
        audit=values["audit"],
        trace=values["trace"],
    )
    values["package_identity"] = changes.get(
        "package_identity",
        identity,
    )
    return module.PrimitiveExecutionEvidencePackage(**values)


def test_public_api_is_exact() -> None:
    assert _module().__all__ == PUBLIC_API


def test_package_is_frozen_with_exact_fields() -> None:
    package = _package()

    assert tuple(field.name for field in fields(package)) == FIELDS
    with pytest.raises(FrozenInstanceError):
        package.package_identity = IDENTITIES[6]


@pytest.mark.parametrize("field", ("result", "audit", "trace"))
def test_package_requires_exact_carriers(field: str) -> None:
    with pytest.raises(TypeError):
        _package(**{field: {}})


def test_package_rejects_mixed_execution_primitive() -> None:
    result, audit, trace = _carriers()
    mixed_audit = replace(audit, primitive_id=PrimitiveId.LOAD_RAW_BYTES)

    with pytest.raises(ValueError):
        _package(result=result, audit=mixed_audit, trace=trace)


@pytest.mark.parametrize("field", ("contract_identity", "dispatch_identity"))
def test_package_rejects_mixed_authority_chain(field: str) -> None:
    result, audit, trace = _carriers()
    mixed_audit = replace(audit, **{field: IDENTITIES[6]})

    with pytest.raises(ValueError):
        _package(result=result, audit=mixed_audit, trace=trace)


def test_package_rejects_mixed_registry_authority() -> None:
    result, audit, trace = _carriers()
    mixed_audit = replace(
        audit,
        registry_authority_identity=IDENTITIES[6],
    )

    with pytest.raises(ValueError):
        _package(result=result, audit=mixed_audit, trace=trace)


def test_package_rejects_trace_not_bound_to_result_and_audit() -> None:
    result, audit, trace = _carriers()
    changed_result = replace(result, output=IntegerValue(6))

    with pytest.raises(ValueError):
        _package(result=changed_result, audit=audit, trace=trace)


def test_package_rejects_mismatched_package_identity() -> None:
    with pytest.raises(ValueError):
        _package(package_identity=IDENTITIES[6])


def test_package_identity_is_deterministic_across_carrier_instances() -> None:
    first = _package()
    second = _package()

    assert first.package_identity == second.package_identity
    assert first is not second


def test_package_verifies_without_rewriting_upstream_carriers() -> None:
    result, audit, trace = _carriers()
    originals = (
        result,
        audit,
        trace,
        result.contract_identity,
        audit.contract_identity,
        trace.trace_identity,
    )

    package = _package(result=result, audit=audit, trace=trace)

    assert package.result is result
    assert package.audit is audit
    assert package.trace is trace
    assert originals == (
        result,
        audit,
        trace,
        result.contract_identity,
        audit.contract_identity,
        trace.trace_identity,
    )
