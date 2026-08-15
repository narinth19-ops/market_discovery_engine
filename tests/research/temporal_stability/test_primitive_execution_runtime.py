from __future__ import annotations

import hashlib
import importlib
import inspect
import json

import pytest

from src.research.temporal_stability.execution_values import (
    BooleanValue,
    IntegerValue,
)
from src.research.temporal_stability.primitive_contract_domain import (
    A7FailureCode,
    PrimitiveId,
)
from src.research.temporal_stability.primitive_execution_identity import (
    get_execution_output_identity,
)
from src.research.temporal_stability.primitive_execution_failure import (
    PrimitiveExecutionError,
)


MODULE = "src.research.temporal_stability.primitive_execution_runtime"

PUBLIC_API = (
    "PrimitiveExecutionRuntime",
    "execute_primitive",
)


def _module():
    return importlib.import_module(MODULE)


def _inventory_identity() -> str:
    from src.research.temporal_stability.primitive_contract_registry import (
        get_primitive_contract_authority_identity,
        get_primitive_registry_version,
    )

    preimage = {
        "primitive_registry_version": get_primitive_registry_version(),
        "registry_authority_identity": (
            get_primitive_contract_authority_identity()
        ),
        "primitive_order": [
            primitive_id.value
            for primitive_id in PrimitiveId
        ],
    }

    encoded = json.dumps(
        preimage,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _binding():
    from src.research.temporal_stability.primitive_registry_binding import (
        bind_primitive_registry,
    )
    from src.research.temporal_stability.primitive_contract_registry import (
        get_primitive_contract_authority_identity,
        get_primitive_registry_version,
    )

    return bind_primitive_registry(
        (
            PrimitiveId.INTEGER_ADD.value,
        ),
        registry_version=get_primitive_registry_version(),
        registry_authority_identity=(
            get_primitive_contract_authority_identity()
        ),
        primitive_inventory_identity=_inventory_identity(),
    )


def _dispatch():
    try:
        module = importlib.import_module(
            "src.research.temporal_stability.primitive_runtime_dispatch"
        )
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.4 runtime dispatch boundary is missing: {error}")

    runtime = _module()
    return module.build_runtime_dispatch_registry(
        (
            module.RuntimeImplementation(
                primitive_id=PrimitiveId.INTEGER_ADD,
                implementation_id="A7_INTEGER_ADD_V1",
                implementation_version=1,
                handler=runtime._execute_integer_add,
            ),
        ),
        dispatch_version=1,
    )


def _contract_identity(contract: object) -> str:
    from src.research.temporal_stability import primitive_contract_registry

    projection = primitive_contract_registry._canonical_contract_projection(
        contract
    )
    encoded = json.dumps(
        projection,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API


def test_integer_add_executes_through_bound_registry() -> None:
    module = _module()
    audit_module = importlib.import_module(
        "src.research.temporal_stability.primitive_execution_audit"
    )
    result_module = importlib.import_module(
        "src.research.temporal_stability.primitive_execution_result"
    )
    binding = _binding()
    dispatch = _dispatch()

    evidence = module.execute_primitive(
        PrimitiveId.INTEGER_ADD,
        (
            IntegerValue(2),
            IntegerValue(3),
        ),
        binding=binding,
        dispatch=dispatch,
    )

    evidence_module = importlib.import_module(
        "src.research.temporal_stability.primitive_execution_evidence"
    )
    assert type(evidence) is evidence_module.PrimitiveExecutionEvidencePackage
    result, audit, trace = evidence.result, evidence.audit, evidence.trace
    assert type(result) is result_module.PrimitiveExecutionResult
    assert result.output == IntegerValue(5)
    assert result != IntegerValue(5)
    assert result.primitive_id is PrimitiveId.INTEGER_ADD
    assert result.registry_version == binding.registry_version
    assert (
        result.registry_authority_identity
        == binding.registry_authority_identity
    )
    assert (
        result.dispatch_identity
        == dispatch.implementation_inventory_identity
    )
    assert result.contract_identity == _contract_identity(
        binding.contracts[0]
    )
    assert type(audit) is audit_module.PrimitiveExecutionAudit
    assert audit.primitive_id is result.primitive_id
    assert (
        audit.registry_authority_identity
        == result.registry_authority_identity
    )
    assert audit.dispatch_identity == result.dispatch_identity
    assert audit.contract_identity == result.contract_identity
    assert audit.input_validation_completed is True
    assert audit.output_validation_completed is True
    trace_module = importlib.import_module(
        "src.research.temporal_stability.primitive_execution_trace"
    )
    assert type(trace) is trace_module.PrimitiveExecutionTrace
    assert trace.primitive_id is result.primitive_id
    assert trace.contract_identity == result.contract_identity
    assert trace.dispatch_identity == result.dispatch_identity
    assert trace.output_identity == get_execution_output_identity(
        PrimitiveId.INTEGER_ADD,
        result.output,
    )


def test_integer_add_rejects_boolean_substitution() -> None:
    module = _module()

    with pytest.raises(PrimitiveExecutionError) as error:
        module.execute_primitive(
            PrimitiveId.INTEGER_ADD,
            (
                BooleanValue(True),
                IntegerValue(1),
            ),
            binding=_binding(),
            dispatch=_dispatch(),
        )

    assert (
        error.value.failure_code
        is A7FailureCode.INPUT_TYPE_FAILURE
    )


def test_runtime_requires_bound_registry() -> None:
    module = _module()

    with pytest.raises(TypeError):
        module.execute_primitive(
            PrimitiveId.INTEGER_ADD,
            (
                IntegerValue(1),
                IntegerValue(2),
            ),
            binding=None,
            dispatch=_dispatch(),
        )


def test_runtime_requires_dispatch_registry() -> None:
    module = _module()
    with pytest.raises(TypeError):
        module.execute_primitive(
            PrimitiveId.INTEGER_ADD,
            (IntegerValue(1), IntegerValue(2)),
            binding=_binding(),
            dispatch=None,
        )


def test_runtime_rejects_wrong_dispatch_registry() -> None:
    module = _module()
    with pytest.raises(TypeError):
        module.execute_primitive(
            PrimitiveId.INTEGER_ADD,
            (IntegerValue(1), IntegerValue(2)),
            binding=_binding(),
            dispatch={"INTEGER_ADD": module._execute_integer_add},
        )


def test_unknown_runtime_implementation_fails_closed() -> None:
    module = _module()

    with pytest.raises(PrimitiveExecutionError) as error:
        module.execute_primitive(
            PrimitiveId.LOAD_RAW_BYTES,
            (
                IntegerValue(1),
            ),
            binding=_binding(),
            dispatch=_dispatch(),
        )

    assert (
        error.value.failure_code
        is A7FailureCode.CONTRACT_UNAVAILABLE
    )


def test_runtime_has_no_hard_coded_primitive_conditional() -> None:
    source = importlib.import_module(MODULE).__file__
    assert source is not None
    with open(source, encoding="utf-8") as stream:
        text = stream.read()
    assert "if primitive_id is PrimitiveId.INTEGER_ADD" not in text


def test_runtime_validation_order_is_contract_driven(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    runtime = _module()
    dispatch_module = importlib.import_module(
        "src.research.temporal_stability.primitive_runtime_dispatch"
    )
    events: list[tuple[str, object]] = []

    def validating_inputs(contract: object, inputs: tuple[object, ...]):
        events.append(("validate_inputs", contract))
        return inputs

    def handler(inputs: tuple[object, ...]) -> IntegerValue:
        events.append(("handler", inputs))
        return IntegerValue(5)

    def validating_output(contract: object, output: object):
        events.append(("validate_output", contract))
        return output

    monkeypatch.setattr(runtime, "validate_inputs", validating_inputs)
    monkeypatch.setattr(runtime, "validate_output", validating_output)
    dispatch = dispatch_module.build_runtime_dispatch_registry(
        (
            dispatch_module.RuntimeImplementation(
                primitive_id=PrimitiveId.INTEGER_ADD,
                implementation_id="A7_INTEGER_ADD_ORDER_PROBE_V1",
                implementation_version=1,
                handler=handler,
            ),
        ),
        dispatch_version=1,
    )
    binding = _binding()

    evidence = runtime.execute_primitive(
        PrimitiveId.INTEGER_ADD,
        (IntegerValue(2), IntegerValue(3)),
        binding=binding,
        dispatch=dispatch,
    )

    result, audit, trace = evidence.result, evidence.audit, evidence.trace
    assert result.output == IntegerValue(5)
    assert audit.input_validation_completed is True
    assert audit.output_validation_completed is True
    assert trace.validation_stage_sequence[-2:] == (
        "RESULT_CREATED",
        "AUDIT_CREATED",
    )
    assert [event[0] for event in events] == [
        "validate_inputs",
        "handler",
        "validate_output",
    ]
    assert events[0][1] is binding.contracts[0]
    assert events[2][1] is binding.contracts[0]


def test_runtime_validation_does_not_mutate_binding() -> None:
    runtime = _module()
    binding = _binding()
    original = repr(binding)

    runtime.execute_primitive(
        PrimitiveId.INTEGER_ADD,
        (IntegerValue(2), IntegerValue(3)),
        binding=binding,
        dispatch=_dispatch(),
    )

    assert repr(binding) == original


def test_result_creation_does_not_mutate_authority_chain() -> None:
    runtime = _module()
    binding = _binding()
    dispatch = _dispatch()
    contract = binding.contracts[0]
    originals = (repr(binding), repr(dispatch), repr(contract))

    runtime.execute_primitive(
        PrimitiveId.INTEGER_ADD,
        (IntegerValue(2), IntegerValue(3)),
        binding=binding,
        dispatch=dispatch,
    )

    assert (repr(binding), repr(dispatch), repr(contract)) == originals


def test_audit_creation_does_not_mutate_authority_chain() -> None:
    runtime = _module()
    binding = _binding()
    dispatch = _dispatch()
    contract = binding.contracts[0]
    originals = (repr(binding), repr(dispatch), repr(contract))

    evidence = runtime.execute_primitive(
        PrimitiveId.INTEGER_ADD,
        (IntegerValue(2), IntegerValue(3)),
        binding=binding,
        dispatch=dispatch,
    )

    result, audit, trace = evidence.result, evidence.audit, evidence.trace
    assert result.contract_identity == audit.contract_identity
    assert trace.contract_identity == result.contract_identity
    assert (repr(binding), repr(dispatch), repr(contract)) == originals


def test_integer_add_handler_is_computation_only() -> None:
    dispatch_module = importlib.import_module(
        "src.research.temporal_stability.primitive_runtime_dispatch"
    )
    source = inspect.getsource(dispatch_module._execute_integer_add)

    assert "PrimitiveExecutionError" not in source
    assert "A7FailureCode" not in source
    assert "len(inputs)" not in source
    assert "IntegerValue for value in inputs" not in source
