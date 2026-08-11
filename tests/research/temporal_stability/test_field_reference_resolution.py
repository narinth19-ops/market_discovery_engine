from __future__ import annotations

import importlib

import pytest

from src.research.temporal_stability.field_reference_values import (
    FieldReferenceSequenceValue,
    OriginQualifiedFieldReference,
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
from src.research.temporal_stability.primitive_execution_failure import (
    PrimitiveExecutionError,
)


MODULE = "src.research.temporal_stability.field_reference_resolution"

PUBLIC_API = (
    "resolve_field_reference",
    "resolve_field_reference_sequence",
)


def _module():
    return importlib.import_module(MODULE)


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
            TableField(
                FieldIdentity("source_b", "candidate"),
                "source_b.candidate",
                ExecutionValueKind.UTF8_STRING,
                False,
            ),
        )
    )


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API


def test_unqualified_reference_resolves_exact_display_name() -> None:
    module = _module()
    schema = _schema()

    resolved = module.resolve_field_reference(
        schema,
        UnqualifiedFieldReference("candidate"),
    )

    assert resolved is schema.fields[0]


def test_origin_qualified_reference_resolves_exact_field_identity() -> None:
    module = _module()
    schema = _schema()

    resolved = module.resolve_field_reference(
        schema,
        OriginQualifiedFieldReference(
            "source_b",
            "candidate",
        ),
    )

    assert resolved is schema.fields[2]


def test_unqualified_reference_does_not_fallback_to_field_identity() -> None:
    module = _module()
    schema = _schema()

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.resolve_field_reference(
            schema,
            UnqualifiedFieldReference("source_a.candidate"),
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


def test_qualified_reference_does_not_fallback_to_display_name() -> None:
    module = _module()
    schema = _schema()

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.resolve_field_reference(
            schema,
            OriginQualifiedFieldReference(
                "source_b",
                "source_b.candidate",
            ),
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


@pytest.mark.parametrize(
    "reference",
    (
        UnqualifiedFieldReference("missing"),
        OriginQualifiedFieldReference(
            "missing_source",
            "candidate",
        ),
    ),
)
def test_zero_match_maps_to_parameter_schema_failure(
    reference: object,
) -> None:
    module = _module()
    schema = _schema()

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.resolve_field_reference(
            schema,
            reference,
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


def test_resolution_is_case_sensitive_and_does_not_normalize_unicode() -> None:
    module = _module()

    schema = TableSchema(
        (
            TableField(
                FieldIdentity("source", "Candidate"),
                "Candidate",
                ExecutionValueKind.UTF8_STRING,
                False,
            ),
            TableField(
                FieldIdentity("source", "é"),
                "é",
                ExecutionValueKind.UTF8_STRING,
                False,
            ),
        )
    )

    for reference in (
        UnqualifiedFieldReference("candidate"),
        UnqualifiedFieldReference("e\u0301"),
    ):
        with pytest.raises(PrimitiveExecutionError) as raised:
            module.resolve_field_reference(
                schema,
                reference,
            )

        assert (
            raised.value.failure_code
            is A7FailureCode.PARAMETER_SCHEMA_FAILURE
        )


def test_resolution_requires_exact_table_schema() -> None:
    module = _module()

    with pytest.raises(TypeError):
        module.resolve_field_reference(
            object(),
            UnqualifiedFieldReference("candidate"),
        )


@pytest.mark.parametrize(
    "reference",
    (
        "candidate",
        FieldIdentity("source_a", "candidate"),
        object(),
        None,
    ),
)
def test_resolution_requires_exact_closed_reference_carrier(
    reference: object,
) -> None:
    module = _module()

    with pytest.raises(TypeError):
        module.resolve_field_reference(
            _schema(),
            reference,
        )


def test_sequence_resolution_preserves_reference_order_and_field_identity() -> None:
    module = _module()
    schema = _schema()

    references = FieldReferenceSequenceValue(
        (
            OriginQualifiedFieldReference(
                "source_b",
                "candidate",
            ),
            UnqualifiedFieldReference("test_year"),
            UnqualifiedFieldReference("candidate"),
        )
    )

    resolved = module.resolve_field_reference_sequence(
        schema,
        references,
    )

    assert resolved == (
        schema.fields[2],
        schema.fields[1],
        schema.fields[0],
    )
    assert resolved[0] is schema.fields[2]
    assert resolved[1] is schema.fields[1]
    assert resolved[2] is schema.fields[0]


def test_sequence_resolution_requires_exact_sequence_carrier() -> None:
    module = _module()

    reference = UnqualifiedFieldReference("candidate")

    for invalid in (
        (reference,),
        [reference],
        reference,
    ):
        with pytest.raises(TypeError):
            module.resolve_field_reference_sequence(
                _schema(),
                invalid,
            )


def test_sequence_resolution_propagates_first_resolution_failure() -> None:
    module = _module()
    schema = _schema()

    references = FieldReferenceSequenceValue(
        (
            UnqualifiedFieldReference("candidate"),
            UnqualifiedFieldReference("missing"),
            UnqualifiedFieldReference("test_year"),
        )
    )

    with pytest.raises(PrimitiveExecutionError) as raised:
        module.resolve_field_reference_sequence(
            schema,
            references,
        )

    assert (
        raised.value.failure_code
        is A7FailureCode.PARAMETER_SCHEMA_FAILURE
    )


def test_module_does_not_parse_raw_tokens_or_execute_primitives() -> None:
    module = _module()

    prohibited = (
        "parse",
        "split",
        "execute",
        "dispatch",
        "primitive",
        "group",
        "join",
        "resource",
        "reconciliation",
    )

    assert all(
        token not in name.lower()
        for token in prohibited
        for name in module.__all__
    )
