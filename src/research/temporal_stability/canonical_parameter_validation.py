"""Canonical A7 parameter value validation boundary."""

from __future__ import annotations

from src.research.temporal_stability.field_reference_resolution import (
    resolve_field_reference,
    resolve_field_reference_sequence,
)
from src.research.temporal_stability.field_reference_values import (
    FieldReferenceSequenceValue,
    OriginQualifiedFieldReference,
    UnqualifiedFieldReference,
)
from src.research.temporal_stability.ordered_execution_values import (
    TableSchema,
)
from src.research.temporal_stability.primitive_contract_domain import (
    A7FailureCode,
    ParameterBindingRule,
    PrimitiveParameterContract,
)
from src.research.temporal_stability.primitive_execution_failure import (
    PrimitiveExecutionError,
)


__all__ = (
    "validate_canonical_parameter_value",
)


def _fail(message: str) -> None:
    raise PrimitiveExecutionError(
        message,
        failure_code=A7FailureCode.PARAMETER_SCHEMA_FAILURE,
    )


def _require_parameter_contract(
    parameter: object,
) -> PrimitiveParameterContract:
    if type(parameter) is not PrimitiveParameterContract:
        raise TypeError(
            "parameter must be an exact PrimitiveParameterContract"
        )
    return parameter


def _validate_nonnegative(value: object) -> object:
    if type(value) is not int or value < 0:
        _fail("parameter must be an exact nonnegative integer")
    return value


def _validate_exact_boolean(value: object) -> object:
    if type(value) is not bool:
        _fail("parameter must be an exact boolean")
    return value


def _validate_exact_enum_literal(
    parameter: PrimitiveParameterContract,
    value: object,
) -> object:
    if type(value) is not str:
        _fail("enum literal parameter must be an exact string")

    if value not in parameter.allowed_literals:
        _fail("enum literal parameter is outside the closed literal domain")

    return value


def _validate_ordered_unique_strings(
    parameter: PrimitiveParameterContract,
    value: object,
) -> object:
    if type(value) is not tuple:
        _fail("ordered literal sequence must be an exact tuple")

    minimum = parameter.minimum_cardinality
    maximum = parameter.maximum_cardinality

    if minimum is not None and len(value) < minimum:
        _fail("ordered literal sequence is below minimum cardinality")

    if maximum is not None and len(value) > maximum:
        _fail("ordered literal sequence exceeds maximum cardinality")

    if any(type(member) is not str for member in value):
        _fail("ordered literal sequence members must be exact strings")

    if parameter.unique_members is True and len(set(value)) != len(value):
        _fail("ordered literal sequence members must be unique")

    if parameter.allowed_literals:
        if any(member not in parameter.allowed_literals for member in value):
            _fail(
                "ordered literal sequence contains an undeclared literal"
            )

    return value


def _validate_field_reference(
    value: object,
    *,
    table_schema: TableSchema | None,
) -> object:
    if table_schema is None:
        _fail("field reference validation requires table schema context")

    if type(table_schema) is not TableSchema:
        raise TypeError("table_schema must be an exact TableSchema or None")

    if type(value) not in {
        UnqualifiedFieldReference,
        OriginQualifiedFieldReference,
    }:
        _fail("field reference parameter has invalid carrier")

    return resolve_field_reference(
        table_schema,
        value,
    )


def _validate_field_reference_sequence(
    value: object,
    *,
    table_schema: TableSchema | None,
) -> object:
    if table_schema is None:
        _fail(
            "field reference sequence validation requires "
            "table schema context"
        )

    if type(table_schema) is not TableSchema:
        raise TypeError("table_schema must be an exact TableSchema or None")

    if type(value) is not FieldReferenceSequenceValue:
        _fail("field reference sequence parameter has invalid carrier")

    return resolve_field_reference_sequence(
        table_schema,
        value,
    )


def validate_canonical_parameter_value(
    parameter: PrimitiveParameterContract,
    value: object,
    *,
    table_schema: TableSchema | None = None,
) -> object:
    """Validate one already-canonical immutable A7 parameter value."""

    parameter = _require_parameter_contract(parameter)
    rule = parameter.binding_rule

    if rule is ParameterBindingRule.NONNEGATIVE:
        return _validate_nonnegative(value)

    if rule is ParameterBindingRule.EXACT_BOOLEAN:
        return _validate_exact_boolean(value)

    if rule is ParameterBindingRule.EXACT_ENUM_LITERAL:
        return _validate_exact_enum_literal(
            parameter,
            value,
        )

    if rule in {
        ParameterBindingRule.EXACT_ORDERED_UNIQUE_ENUM_LITERALS,
        ParameterBindingRule.EXACT_ORDERED_UNIQUE_FIELD_NAMES,
    }:
        return _validate_ordered_unique_strings(
            parameter,
            value,
        )

    if rule is ParameterBindingRule.EXACT_FIELD_RESOLUTION:
        if parameter.configuration_kind.value == "FIELD_REFERENCE":
            return _validate_field_reference(
                value,
                table_schema=table_schema,
            )

        if parameter.configuration_kind.value == "FIELD_REFERENCE_SEQUENCE":
            return _validate_field_reference_sequence(
                value,
                table_schema=table_schema,
            )

        _fail("exact field resolution has unsupported configuration kind")

    _fail(
        f"unsupported canonical parameter binding rule: {rule.value}"
    )
