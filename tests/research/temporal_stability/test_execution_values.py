from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, is_dataclass
import importlib

import pytest


MODULE = "src.research.temporal_stability.execution_values"

PUBLIC_API = (
    "Binary64Value",
    "BooleanValue",
    "EnumValue",
    "IntegerValue",
    "JsonArrayValue",
    "JsonBinary64Value",
    "JsonBooleanValue",
    "JsonIntegerValue",
    "JsonNullValue",
    "JsonObjectValue",
    "JsonStringValue",
    "RawBytesValue",
    "Sha256HexValue",
    "Utf8StringValue",
)

FIELD_INVENTORIES = {
    "BooleanValue": ("value",),
    "IntegerValue": ("value",),
    "Binary64Value": ("bits",),
    "Utf8StringValue": ("value",),
    "EnumValue": ("value",),
    "RawBytesValue": ("value",),
    "Sha256HexValue": ("value",),
    "JsonNullValue": (),
    "JsonBooleanValue": ("value",),
    "JsonIntegerValue": ("value",),
    "JsonBinary64Value": ("bits",),
    "JsonStringValue": ("value",),
    "JsonArrayValue": ("items",),
    "JsonObjectValue": ("items",),
}


def _module():
    return importlib.import_module(MODULE)


def _json_scalars(module):
    return (
        module.JsonNullValue(),
        module.JsonBooleanValue(True),
        module.JsonIntegerValue(7),
        module.JsonBinary64Value(0x3FF0000000000000),
        module.JsonStringValue("alpha"),
    )


def test_public_api_and_frozen_carrier_shapes_are_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API

    for name, expected_fields in FIELD_INVENTORIES.items():
        carrier = getattr(module, name)
        assert is_dataclass(carrier)
        assert carrier.__dataclass_params__.frozen
        assert tuple(field.name for field in fields(carrier)) == expected_fields


def test_boolean_and_integer_are_exact_distinct_kinds() -> None:
    module = _module()

    boolean = module.BooleanValue(True)
    integer = module.IntegerValue(1)

    assert boolean != integer

    for invalid in (1, 0, "true", None):
        with pytest.raises((TypeError, ValueError)):
            module.BooleanValue(invalid)

    for invalid in (True, False, 1.0, "1", None):
        with pytest.raises((TypeError, ValueError)):
            module.IntegerValue(invalid)


def test_integer_is_arbitrary_precision_and_rejects_subclasses() -> None:
    module = _module()

    huge = 1 << 4096
    assert module.IntegerValue(huge).value == huge

    class IntegerSubclass(int):
        pass

    with pytest.raises((TypeError, ValueError)):
        module.IntegerValue(IntegerSubclass(3))


def test_utf8_enum_raw_bytes_and_sha256_remain_exactly_distinct() -> None:
    module = _module()

    text = module.Utf8StringValue("EQ")
    enum = module.EnumValue("EQ")
    raw = module.RawBytesValue(b"EQ")
    digest = module.Sha256HexValue("a" * 64)

    assert text != enum
    assert enum != raw
    assert raw != digest

    with pytest.raises((TypeError, ValueError)):
        module.Utf8StringValue(b"text")
    with pytest.raises((TypeError, ValueError)):
        module.EnumValue(b"EQ")
    with pytest.raises((TypeError, ValueError)):
        module.RawBytesValue(bytearray(b"bytes"))

    for invalid in (
        "A" * 64,
        "a" * 63,
        "sha256:" + "a" * 64,
        "g" * 64,
    ):
        with pytest.raises((TypeError, ValueError)):
            module.Sha256HexValue(invalid)


def test_utf8_carriers_do_not_normalize_trim_or_case_fold() -> None:
    module = _module()

    composed = module.Utf8StringValue("é")
    decomposed = module.Utf8StringValue("e\u0301")
    lower = module.EnumValue("eq")
    upper = module.EnumValue("EQ")
    spaced = module.Utf8StringValue(" alpha ")

    assert composed != decomposed
    assert lower != upper
    assert spaced.value == " alpha "

    with pytest.raises((TypeError, ValueError)):
        module.Utf8StringValue("\ud800")


def test_binary64_preserves_exact_ieee754_bit_identity() -> None:
    module = _module()

    positive_zero = module.Binary64Value(0x0000000000000000)
    negative_zero = module.Binary64Value(0x8000000000000000)
    positive_infinity = module.Binary64Value(0x7FF0000000000000)
    nan_payload = module.Binary64Value(0x7FF8000000000001)

    assert positive_zero != negative_zero
    assert positive_infinity.bits == 0x7FF0000000000000
    assert nan_payload.bits == 0x7FF8000000000001

    for invalid in (
        True,
        -1,
        1 << 64,
        0.0,
        b"\x00" * 8,
    ):
        with pytest.raises((TypeError, ValueError)):
            module.Binary64Value(invalid)


def test_binary64_carrier_does_not_own_signed_zero_or_nan_equality_policy() -> None:
    module = _module()

    assert module.Binary64Value(0x0000000000000000) != module.Binary64Value(
        0x8000000000000000
    )
    assert module.Binary64Value(0x7FF8000000000001) == module.Binary64Value(
        0x7FF8000000000001
    )
    assert module.Binary64Value(0x7FF8000000000001) != module.Binary64Value(
        0x7FF8000000000002
    )


def test_json_scalar_tags_are_exact_and_do_not_collapse_to_a7_scalars() -> None:
    module = _module()

    assert module.JsonBooleanValue(True) != module.BooleanValue(True)
    assert module.JsonIntegerValue(1) != module.IntegerValue(1)
    assert module.JsonStringValue("x") != module.Utf8StringValue("x")

    with pytest.raises((TypeError, ValueError)):
        module.JsonBooleanValue(1)
    with pytest.raises((TypeError, ValueError)):
        module.JsonIntegerValue(True)
    with pytest.raises((TypeError, ValueError)):
        module.JsonStringValue(b"x")


def test_json_binary64_is_finite_only_but_preserves_signed_zero_bits() -> None:
    module = _module()

    positive_zero = module.JsonBinary64Value(0x0000000000000000)
    negative_zero = module.JsonBinary64Value(0x8000000000000000)
    largest_finite = module.JsonBinary64Value(0x7FEFFFFFFFFFFFFF)

    assert positive_zero != negative_zero
    assert largest_finite.bits == 0x7FEFFFFFFFFFFFFF

    for nonfinite in (
        0x7FF0000000000000,
        0xFFF0000000000000,
        0x7FF8000000000000,
        0xFFF8000000000001,
    ):
        with pytest.raises((TypeError, ValueError)):
            module.JsonBinary64Value(nonfinite)


def test_json_null_is_a_distinct_zero_field_tag() -> None:
    module = _module()

    first = module.JsonNullValue()
    second = module.JsonNullValue()

    assert first == second
    assert type(first) is module.JsonNullValue
    assert tuple(fields(type(first))) == ()


def test_json_array_requires_exact_tuple_of_json_values() -> None:
    module = _module()

    scalars = _json_scalars(module)
    nested = module.JsonArrayValue(
        scalars
        + (
            module.JsonArrayValue(()),
            module.JsonObjectValue(()),
        )
    )

    assert nested.items[: len(scalars)] == scalars

    with pytest.raises((TypeError, ValueError)):
        module.JsonArrayValue(list(scalars))

    for invalid in (
        module.IntegerValue(1),
        1,
        "x",
        None,
        b"x",
    ):
        with pytest.raises((TypeError, ValueError)):
            module.JsonArrayValue((invalid,))


def test_json_object_requires_ordered_unique_exact_string_keys_and_json_values() -> None:
    module = _module()

    value = module.JsonObjectValue(
        (
            ("alpha", module.JsonIntegerValue(1)),
            ("beta", module.JsonArrayValue((module.JsonBooleanValue(True),))),
        )
    )

    assert tuple(key for key, _ in value.items) == ("alpha", "beta")

    with pytest.raises((TypeError, ValueError)):
        module.JsonObjectValue(
            [
                ("alpha", module.JsonIntegerValue(1)),
            ]
        )

    with pytest.raises((TypeError, ValueError)):
        module.JsonObjectValue(
            (
                ("alpha", module.JsonIntegerValue(1)),
                ("alpha", module.JsonIntegerValue(2)),
            )
        )

    with pytest.raises((TypeError, ValueError)):
        module.JsonObjectValue(
            (
                (1, module.JsonIntegerValue(1)),
            )
        )

    with pytest.raises((TypeError, ValueError)):
        module.JsonObjectValue(
            (
                ("alpha", module.IntegerValue(1)),
            )
        )


def test_json_object_order_remains_semantically_observable() -> None:
    module = _module()

    first = module.JsonObjectValue(
        (
            ("alpha", module.JsonIntegerValue(1)),
            ("beta", module.JsonIntegerValue(2)),
        )
    )
    second = module.JsonObjectValue(
        (
            ("beta", module.JsonIntegerValue(2)),
            ("alpha", module.JsonIntegerValue(1)),
        )
    )

    assert first != second


def test_all_execution_values_are_deeply_immutable_and_deterministic() -> None:
    module = _module()

    first = module.JsonObjectValue(
        (
            (
                "nested",
                module.JsonArrayValue(
                    (
                        module.JsonNullValue(),
                        module.JsonBinary64Value(0x3FF0000000000000),
                    )
                ),
            ),
        )
    )
    second = module.JsonObjectValue(
        (
            (
                "nested",
                module.JsonArrayValue(
                    (
                        module.JsonNullValue(),
                        module.JsonBinary64Value(0x3FF0000000000000),
                    )
                ),
            ),
        )
    )

    assert first == second
    assert type(first.items) is tuple
    assert type(first.items[0]) is tuple
    assert type(first.items[0][1].items) is tuple

    with pytest.raises(FrozenInstanceError):
        first.items = ()


def test_module_has_no_execution_evaluator_or_resource_policy_behavior() -> None:
    module = _module()

    prohibited = (
        "evaluate",
        "execute",
        "dispatch",
        "resource",
        "reconciliation",
        "primitive_invocation",
        "primitive_result",
    )

    public_names = tuple(name.lower() for name in module.__all__)
    assert all(
        token not in name
        for token in prohibited
        for name in public_names
    )
