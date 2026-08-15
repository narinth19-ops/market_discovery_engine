"""Fail-closed runtime execution boundary for A7 primitives."""

from __future__ import annotations

from dataclasses import dataclass

from .primitive_contract_runtime_validation import (
    validate_inputs,
    validate_output,
)
from .primitive_contract_domain import (
    A7FailureCode,
    PrimitiveId,
)
from .primitive_execution_failure import (
    PrimitiveExecutionError,
)
from .primitive_execution_audit import (
    PrimitiveExecutionAudit,
)
from .primitive_execution_evidence import (
    PrimitiveExecutionEvidencePackage,
)
from .primitive_execution_package_identity import (
    get_execution_package_identity,
)
from .primitive_execution_result import (
    PrimitiveExecutionResult,
)
from .primitive_contract_identity import (
    get_primitive_contract_identity,
)
from .primitive_execution_trace import (
    PrimitiveExecutionTrace,
)

from .primitive_execution_identity import (
    get_execution_carrier_identity,
    get_execution_input_identity,
    get_execution_output_identity,
    get_execution_trace_identity,
    get_runtime_implementation_identity,
)
from .primitive_execution_contract import (
    EXECUTION_VALIDATION_STAGE_SEQUENCE,
)
from .primitive_registry_binding import (
    PrimitiveRegistryBinding,
)
from .primitive_runtime_dispatch import (
    RuntimeDispatchRegistry,
    _execute_integer_add,
)


__all__ = (
    "PrimitiveExecutionRuntime",
    "execute_primitive",
)


@dataclass(frozen=True)
class PrimitiveExecutionRuntime:
    binding: PrimitiveRegistryBinding
    dispatch: RuntimeDispatchRegistry

    def __post_init__(self) -> None:
        if type(self.binding) is not PrimitiveRegistryBinding:
            raise TypeError(
                "binding must be an exact PrimitiveRegistryBinding"
            )
        if type(self.dispatch) is not RuntimeDispatchRegistry:
            raise TypeError(
                "dispatch must be an exact RuntimeDispatchRegistry"
            )


def execute_primitive(
    primitive_id: PrimitiveId,
    inputs: tuple[object, ...],
    *,
    binding: PrimitiveRegistryBinding,
    dispatch: RuntimeDispatchRegistry,
) -> PrimitiveExecutionEvidencePackage:
    if type(binding) is not PrimitiveRegistryBinding:
        raise TypeError(
            "binding must be an exact PrimitiveRegistryBinding"
        )

    if type(dispatch) is not RuntimeDispatchRegistry:
        raise TypeError(
            "dispatch must be an exact RuntimeDispatchRegistry"
        )

    if type(primitive_id) is not PrimitiveId:
        raise TypeError(
            "primitive_id must be an exact PrimitiveId"
        )

    if primitive_id.value not in binding.primitive_ids:
        raise PrimitiveExecutionError(
            failure_code=A7FailureCode.CONTRACT_UNAVAILABLE
        )

    if (
        dispatch.primitive_registry_version != binding.registry_version
        or dispatch.primitive_registry_authority_identity
        != binding.registry_authority_identity
        or dispatch.primitive_inventory_identity
        != binding.primitive_inventory_identity
    ):
        raise PrimitiveExecutionError(
            failure_code=A7FailureCode.CONTRACT_UNAVAILABLE
        )

    contract = next(
        (
            value
            for value in binding.contracts
            if value.primitive_id is primitive_id
        ),
        None,
    )
    if contract is None:
        raise PrimitiveExecutionError(
            failure_code=A7FailureCode.CONTRACT_UNAVAILABLE
        )

    validated_inputs = validate_inputs(contract, inputs)

    implementation = next(
        (
            value
            for value in dispatch.implementations
            if value.primitive_id is primitive_id
        ),
        None,
    )
    if implementation is not None:
        output = implementation.handler(validated_inputs)
        validated_output = validate_output(contract, output)
        result = PrimitiveExecutionResult(
            primitive_id=primitive_id,
            output=validated_output,
            registry_version=binding.registry_version,
            registry_authority_identity=(
                binding.registry_authority_identity
            ),
            dispatch_identity=(
                dispatch.implementation_inventory_identity
            ),
            contract_identity=get_primitive_contract_identity(contract),
        )
        audit = PrimitiveExecutionAudit(
            primitive_id=primitive_id,
            registry_authority_identity=(
                result.registry_authority_identity
            ),
            dispatch_identity=result.dispatch_identity,
            contract_identity=result.contract_identity,
            input_validation_completed=True,
            output_validation_completed=True,
        )
        trace_facts = {
            "primitive_id": primitive_id,
            "input_identity": get_execution_input_identity(
                primitive_id,
                validated_inputs,
            ),
            "output_identity": get_execution_output_identity(
                primitive_id,
                validated_output,
            ),
            "contract_identity": result.contract_identity,
            "dispatch_identity": result.dispatch_identity,
            "implementation_identity": get_runtime_implementation_identity(
                implementation
            ),
            "result_identity": get_execution_carrier_identity(result),
            "audit_identity": get_execution_carrier_identity(audit),
            "validation_stage_sequence": EXECUTION_VALIDATION_STAGE_SEQUENCE,
        }
        trace = PrimitiveExecutionTrace(
            **trace_facts,
            trace_identity=get_execution_trace_identity(**trace_facts),
        )
        return PrimitiveExecutionEvidencePackage(
            result=result,
            audit=audit,
            trace=trace,
            package_identity=get_execution_package_identity(
                result=result,
                audit=audit,
                trace=trace,
            ),
        )

    raise PrimitiveExecutionError(
        failure_code=A7FailureCode.CONTRACT_UNAVAILABLE
    )
