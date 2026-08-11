"""Exact A7 field-reference resolution against immutable table schemas."""

from __future__ import annotations

from src.research.temporal_stability.field_reference_values import (
    FieldReferenceSequenceValue,
    OriginQualifiedFieldReference,
    UnqualifiedFieldReference,
)
from src.research.temporal_stability.ordered_execution_values import (
    TableField,
    TableSchema,
)
from src.research.temporal_stability.primitive_contract_domain import (
    A7FailureCode,
)
from src.research.temporal_stability.primitive_execution_failure import (
    PrimitiveExecutionError,
)


__all__ = (
    "resolve_field_reference",
    "resolve_field_reference_sequence",
)


_FieldReference = (
    UnqualifiedFieldReference | OriginQualifiedFieldReference
)


def _require_exact_schema(schema: object) -> TableSchema:
    if type(schema) is not TableSchema:
        raise TypeError("schema must be an exact TableSchema")
    return schema


def _require_exact_reference(
    reference: object,
) -> _FieldReference:
    if type(reference) is UnqualifiedFieldReference:
        return reference

    if type(reference) is OriginQualifiedFieldReference:
        return reference

    raise TypeError(
        "reference must be an exact closed field-reference carrier"
    )


def _matches(
    schema: TableSchema,
    reference: _FieldReference,
) -> tuple[TableField, ...]:
    if type(reference) is UnqualifiedFieldReference:
        return tuple(
            field
            for field in schema.fields
            if field.display_name == reference.display_name
        )

    return tuple(
        field
        for field in schema.fields
        if (
            field.identity.origin_alias == reference.origin_alias
            and field.identity.origin_field_name
            == reference.origin_field_name
        )
    )


def resolve_field_reference(
    schema: TableSchema,
    reference: _FieldReference,
) -> TableField:
    resolved_schema = _require_exact_schema(schema)
    resolved_reference = _require_exact_reference(reference)

    matches = _matches(
        resolved_schema,
        resolved_reference,
    )

    if not matches:
        raise PrimitiveExecutionError(
            "field reference did not resolve",
            failure_code=A7FailureCode.PARAMETER_SCHEMA_FAILURE,
        )

    if len(matches) > 1:
        raise PrimitiveExecutionError(
            "field reference resolved to multiple fields",
            failure_code=A7FailureCode.CONFLICT_FAILURE,
        )

    return matches[0]


def resolve_field_reference_sequence(
    schema: TableSchema,
    references: FieldReferenceSequenceValue,
) -> tuple[TableField, ...]:
    resolved_schema = _require_exact_schema(schema)

    if type(references) is not FieldReferenceSequenceValue:
        raise TypeError(
            "references must be an exact "
            "FieldReferenceSequenceValue"
        )

    return tuple(
        resolve_field_reference(
            resolved_schema,
            reference,
        )
        for reference in references.references
    )
