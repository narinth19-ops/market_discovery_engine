from __future__ import annotations

import hashlib
import importlib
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
def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API


def test_integer_add_executes_through_bound_registry() -> None:
    module = _module()

    result = module.execute_primitive(
        PrimitiveId.INTEGER_ADD,
        (
            IntegerValue(2),
            IntegerValue(3),
        ),
        binding=_binding(),
        dispatch=_dispatch(),
    )

    assert result == IntegerValue(5)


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
