from __future__ import annotations

import importlib

import pytest

from src.research.temporal_stability.field_reference_values import (
    FieldReferenceSequenceValue,
    UnqualifiedFieldReference,
)
from src.research.temporal_stability.ordered_execution_values import (
    FieldIdentity,
    TableField,
    TableSchema,
)
from src.research.temporal_stability.primitive_contract_domain import (
    A7FailureCode,
    ExecutionValueKind,
)
from src.research.temporal_stability.primitive_contract_registry import (
    get_primitive_contract,
)
from src.research.temporal_stability.primitive_execution_failure import (
    PrimitiveExecutionError,
)


MODULE = (
    "src.research.temporal_stability."
    "canonical_parameter_validation"
)

PUBLIC_API = (
    "validate_canonical_parameter_value",
)


def _module():
    return importlib.import_module(MODULE)


def _parameter(
    primitive_id: str,
    name: str,
):
    contract = get_primitive_contract(primitive_id)

    return next(
        parameter
        for parameter in contract.ordered_parameters
        if parameter.name == name
    )


def _schema() -> TableSchema:
    return TableSchema(
        (
            TableField(
                FieldIdentity("source_a", "candidate"),
                "candidate",
                ExecutionValueKind.UTF8_STRING,
                False,
            ),
            TableField(
                FieldIdentity("source_a", "test_year"),
                "test_year",
                ExecutionValueKind.INTEGER,
                False,
            ),
        )
    )


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API


@pytest.mark.parametrize(
    "value",
    (
        0,
        1,
        2**256,
    ),
)
def test_nonnegative_integer_parameter_accepts_exact_integer(
    value: int,
) -> None:
    module = _module()
    parameter = _parameter(
        "BOOLEAN_ALL",
        "minimum_inputs",
    )

    result = module.validate_canonical_parameter_value(
        parameter,
        value,
    )

    assert result is value


@pytest.mark.parametrize(
    "invalid",
    (
        -1,
        True,
        False,
        1.0,
        "1",
        None,
    ),
)
def test_nonnegative_integer_parameter_rejects_invalid_value(
    invalid: object,
) -> None:
    module = _module()
    parameter = _parameter(
        "BOOLEAN_ALL",
        "minimum_inputs",
    )

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.validate_canonical_parameter_value(
            parameter,
            invalid,
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


@pytest.mark.parametrize(
    "value",
    (
        True,
        False,
    ),
)
def test_exact_boolean_parameter_accepts_only_exact_bool(
    value: bool,
) -> None:
    module = _module()
    parameter = _parameter(
        "COMPARE_MANIFEST_TREE",
        "manifest_excludes_self",
    )

    result = module.validate_canonical_parameter_value(
        parameter,
        value,
    )

    assert result is value


@pytest.mark.parametrize(
    "invalid",
    (
        0,
        1,
        "True",
        None,
    ),
)
def test_exact_boolean_parameter_rejects_non_bool(
    invalid: object,
) -> None:
    module = _module()
    parameter = _parameter(
        "COMPARE_MANIFEST_TREE",
        "manifest_excludes_self",
    )

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.validate_canonical_parameter_value(
            parameter,
            invalid,
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


@pytest.mark.parametrize(
    "value",
    (
        "MISSING",
        "HASH_OR_BYTES",
        "UNEXPECTED",
    ),
)
def test_exact_enum_literal_accepts_declared_canonical_literals(
    value: str,
) -> None:
    module = _module()
    parameter = _parameter(
        "COMPARE_MANIFEST_TREE",
        "mode",
    )

    result = module.validate_canonical_parameter_value(
        parameter,
        value,
    )

    assert result is value


@pytest.mark.parametrize(
    "invalid",
    (
        "missing",
        "Missing",
        " MISSING",
        "MISSING ",
        "",
        1,
        True,
        None,
    ),
)
def test_exact_enum_literal_rejects_unknown_or_non_string_value(
    invalid: object,
) -> None:
    module = _module()
    parameter = _parameter(
        "COMPARE_MANIFEST_TREE",
        "mode",
    )

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.validate_canonical_parameter_value(
            parameter,
            invalid,
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


def test_ordered_unique_enum_literals_require_exact_tuple() -> None:
    module = _module()
    parameter = _parameter(
        "VALIDATE_ENUM",
        "allowed",
    )

    value = ("matched", "unmatched")

    result = module.validate_canonical_parameter_value(
        parameter,
        value,
    )

    assert result is value

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.validate_canonical_parameter_value(
            parameter,
            ["matched", "unmatched"],
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


@pytest.mark.parametrize(
    "invalid",
    (
        (),
        ("matched", "matched"),
        ("matched", 1),
        ("matched", True),
    ),
)
def test_ordered_unique_enum_literals_fail_closed(
    invalid: object,
) -> None:
    module = _module()
    parameter = _parameter(
        "VALIDATE_ENUM",
        "allowed",
    )

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.validate_canonical_parameter_value(
            parameter,
            invalid,
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


def test_field_reference_validation_delegates_exact_resolution() -> None:
    module = _module()
    parameter = _parameter(
        "VALIDATE_ENUM",
        "field",
    )
    schema = _schema()
    reference = UnqualifiedFieldReference("candidate")

    result = module.validate_canonical_parameter_value(
        parameter,
        reference,
        table_schema=schema,
    )

    assert result is schema.fields[0]


def test_field_reference_validation_requires_schema_context() -> None:
    module = _module()
    parameter = _parameter(
        "VALIDATE_ENUM",
        "field",
    )

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.validate_canonical_parameter_value(
            parameter,
            UnqualifiedFieldReference("candidate"),
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


def test_field_reference_sequence_preserves_reference_order() -> None:
    module = _module()
    parameter = _parameter(
        "GROUP_TABLE",
        "keys",
    )
    schema = _schema()
    references = FieldReferenceSequenceValue(
        (
            UnqualifiedFieldReference("test_year"),
            UnqualifiedFieldReference("candidate"),
        )
    )

    result = module.validate_canonical_parameter_value(
        parameter,
        references,
        table_schema=schema,
    )

    assert result == (
        schema.fields[1],
        schema.fields[0],
    )


def test_validator_does_not_freeze_or_normalize_mutable_sequences() -> None:
    module = _module()
    parameter = _parameter(
        "VALIDATE_ENUM",
        "allowed",
    )

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.validate_canonical_parameter_value(
            parameter,
            ["matched"],
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


def test_unsupported_binding_rule_fails_closed() -> None:
    module = _module()
    parameter = _parameter(
        "JSON_POINTER_GET",
        "pointer",
    )

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.validate_canonical_parameter_value(
            parameter,
            "/candidate",
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


def test_module_does_not_define_invocation_or_primitive_execution() -> None:
    module = _module()

    prohibited = (
        "invoke",
        "execute",
        "dispatch",
        "reconciliation",
        "resource",
    )

    assert all(
        token not in name.lower()
        for token in prohibited
        for name in module.__all__
    )
