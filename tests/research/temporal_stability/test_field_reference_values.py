from __future__ import annotations

from dataclasses import FrozenInstanceError
import importlib

import pytest


MODULE = "src.research.temporal_stability.field_reference_values"

PUBLIC_API = (
    "FieldReferenceForm",
    "FieldReferenceSequenceValue",
    "OriginQualifiedFieldReference",
    "UnqualifiedFieldReference",
)


def _module():
    return importlib.import_module(MODULE)


def test_public_api_is_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API


def test_field_reference_form_inventory_is_exact() -> None:
    module = _module()

    assert tuple(item.value for item in module.FieldReferenceForm) == (
        "UNQUALIFIED_FIELD_REFERENCE",
        "ORIGIN_QUALIFIED_FIELD_REFERENCE",
    )


def test_unqualified_reference_shape_and_form_are_exact() -> None:
    module = _module()

    value = module.UnqualifiedFieldReference("candidate")

    assert value.display_name == "candidate"
    assert (
        value.form
        is module.FieldReferenceForm.UNQUALIFIED_FIELD_REFERENCE
    )


def test_origin_qualified_reference_shape_and_form_are_exact() -> None:
    module = _module()

    value = module.OriginQualifiedFieldReference(
        "source_a",
        "candidate",
    )

    assert value.origin_alias == "source_a"
    assert value.origin_field_name == "candidate"
    assert (
        value.form
        is module.FieldReferenceForm.ORIGIN_QUALIFIED_FIELD_REFERENCE
    )


@pytest.mark.parametrize(
    "constructor,args",
    (
        ("UnqualifiedFieldReference", ("",)),
        ("OriginQualifiedFieldReference", ("", "candidate")),
        ("OriginQualifiedFieldReference", ("source", "")),
    ),
)
def test_reference_components_must_be_nonempty_exact_utf8_strings(
    constructor: str,
    args: tuple[object, ...],
) -> None:
    module = _module()
    cls = getattr(module, constructor)

    with pytest.raises((TypeError, ValueError)):
        cls(*args)


@pytest.mark.parametrize(
    "constructor,args",
    (
        ("UnqualifiedFieldReference", (1,)),
        ("UnqualifiedFieldReference", (b"candidate",)),
        ("OriginQualifiedFieldReference", (1, "candidate")),
        ("OriginQualifiedFieldReference", ("source", 1)),
    ),
)
def test_reference_components_reject_non_string_carriers(
    constructor: str,
    args: tuple[object, ...],
) -> None:
    module = _module()
    cls = getattr(module, constructor)

    with pytest.raises(TypeError):
        cls(*args)


def test_reference_components_are_not_normalized_or_case_folded() -> None:
    module = _module()

    composed = module.UnqualifiedFieldReference("é")
    decomposed = module.UnqualifiedFieldReference("e\u0301")
    upper = module.UnqualifiedFieldReference("Candidate")
    lower = module.UnqualifiedFieldReference("candidate")

    assert composed != decomposed
    assert upper != lower


def test_structured_carriers_do_not_parse_qualified_raw_tokens() -> None:
    module = _module()

    value = module.UnqualifiedFieldReference("source.candidate")

    assert value.display_name == "source.candidate"
    assert (
        value.form
        is module.FieldReferenceForm.UNQUALIFIED_FIELD_REFERENCE
    )


def test_sequence_requires_exact_nonempty_tuple() -> None:
    module = _module()
    reference = module.UnqualifiedFieldReference("candidate")

    for invalid in (
        [],
        [reference],
    ):
        with pytest.raises(TypeError):
            module.FieldReferenceSequenceValue(invalid)

    with pytest.raises(ValueError):
        module.FieldReferenceSequenceValue(())


def test_sequence_accepts_both_closed_reference_forms() -> None:
    module = _module()

    first = module.UnqualifiedFieldReference("candidate")
    second = module.OriginQualifiedFieldReference(
        "source",
        "test_year",
    )

    value = module.FieldReferenceSequenceValue(
        (first, second),
    )

    assert value.references == (first, second)


def test_sequence_rejects_non_reference_members() -> None:
    module = _module()

    valid = module.UnqualifiedFieldReference("candidate")

    for invalid in (
        (valid, "test_year"),
        (valid, object()),
    ):
        with pytest.raises(TypeError):
            module.FieldReferenceSequenceValue(invalid)


def test_sequence_requires_unique_exact_members() -> None:
    module = _module()

    first = module.UnqualifiedFieldReference("candidate")

    with pytest.raises(ValueError):
        module.FieldReferenceSequenceValue(
            (first, first),
        )


def test_sequence_preserves_authoritative_order() -> None:
    module = _module()

    first = module.UnqualifiedFieldReference("candidate")
    second = module.UnqualifiedFieldReference("test_year")

    left = module.FieldReferenceSequenceValue(
        (first, second),
    )
    right = module.FieldReferenceSequenceValue(
        (second, first),
    )

    assert left.references == (first, second)
    assert right.references == (second, first)
    assert left != right


def test_carriers_are_deeply_immutable() -> None:
    module = _module()

    reference = module.UnqualifiedFieldReference("candidate")
    sequence = module.FieldReferenceSequenceValue(
        (reference,),
    )

    with pytest.raises(FrozenInstanceError):
        reference.display_name = "other"

    with pytest.raises(FrozenInstanceError):
        sequence.references = ()


def test_module_has_no_resolution_parsing_or_execution_behavior() -> None:
    module = _module()

    prohibited = (
        "resolve",
        "lookup",
        "schema",
        "table",
        "execute",
        "dispatch",
        "failure",
        "primitive",
        "split",
        "parse",
    )

    assert all(
        token not in name.lower()
        for token in prohibited
        for name in module.__all__
    )
