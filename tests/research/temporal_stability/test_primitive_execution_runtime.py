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
        )

    assert (
        error.value.failure_code
        is A7FailureCode.CONTRACT_UNAVAILABLE
    )
