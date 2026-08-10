from __future__ import annotations

from dataclasses import FrozenInstanceError, fields, is_dataclass, replace
import importlib

import pytest

from src.research.temporal_stability.execution_values import (
    Binary64Value,
    JsonBinary64Value,
)
from src.research.temporal_stability.primitive_contract_domain import (
    NormativeAuthorityReference,
    PrimitiveId,
)
from src.research.temporal_stability.primitive_contract_registry import (
    get_primitive_contract,
)


MODULE = "src.research.temporal_stability.binary64_equality_policy"

PUBLIC_API = (
    "NormalizedRecordEqualityPolicy",
    "resolve_normalized_record_equality_policy",
    "owner_bound_binary64_equal",
)


def _module():
    return importlib.import_module(MODULE)


def _canonical_authority() -> NormativeAuthorityReference:
    contract = get_primitive_contract(
        PrimitiveId.CLASSIFY_DUPLICATE_GROUPS
    )
    parameter = next(
        item
        for item in contract.ordered_parameters
        if item.name == "signed_zero_policy"
    )
    authority = parameter.authority_reference

    assert type(authority) is NormativeAuthorityReference
    return authority


def _resolved_policy():
    module = _module()
    return module.resolve_normalized_record_equality_policy(
        _canonical_authority()
    )


def test_public_api_and_policy_carrier_are_exact() -> None:
    module = _module()

    assert module.__all__ == PUBLIC_API

    carrier = module.NormalizedRecordEqualityPolicy
    assert is_dataclass(carrier)
    assert carrier.__dataclass_params__.frozen
    assert tuple(field.name for field in fields(carrier)) == (
        "authority_reference",
    )


def test_resolver_accepts_only_canonical_registry_authority_identity() -> None:
    module = _module()

    canonical = _canonical_authority()
    policy = module.resolve_normalized_record_equality_policy(canonical)

    assert type(policy) is module.NormalizedRecordEqualityPolicy
    assert policy.authority_reference is canonical


def test_reconstructed_equal_authority_is_rejected() -> None:
    module = _module()

    canonical = _canonical_authority()
    reconstructed = replace(canonical)

    assert reconstructed == canonical
    assert reconstructed is not canonical

    with pytest.raises((TypeError, ValueError)):
        module.resolve_normalized_record_equality_policy(reconstructed)


@pytest.mark.parametrize(
    "field_name,replacement",
    (
        (
            "authority_identity",
            "sha256:" + "0" * 64,
        ),
        (
            "authority_version",
            2,
        ),
        (
            "selector_value",
            "/exact_zero_integrity_contract",
        ),
    ),
)
def test_wrong_authority_binding_is_rejected(
    field_name: str,
    replacement: object,
) -> None:
    module = _module()

    mutated = replace(
        _canonical_authority(),
        **{field_name: replacement},
    )

    with pytest.raises((TypeError, ValueError)):
        module.resolve_normalized_record_equality_policy(mutated)


def test_policy_is_frozen_and_deterministic() -> None:
    module = _module()

    canonical = _canonical_authority()

    first = module.resolve_normalized_record_equality_policy(canonical)
    second = module.resolve_normalized_record_equality_policy(canonical)

    assert first == second
    assert first.authority_reference is canonical
    assert second.authority_reference is canonical

    with pytest.raises(FrozenInstanceError):
        first.authority_reference = canonical


def test_finite_binary64_uses_numeric_equality() -> None:
    module = _module()
    policy = _resolved_policy()

    one = Binary64Value(0x3FF0000000000000)
    same_one = Binary64Value(0x3FF0000000000000)
    two = Binary64Value(0x4000000000000000)

    assert module.owner_bound_binary64_equal(one, same_one, policy) is True
    assert module.owner_bound_binary64_equal(one, two, policy) is False


def test_signed_zero_is_equal_under_normalized_record_authority() -> None:
    module = _module()
    policy = _resolved_policy()

    positive_zero = Binary64Value(0x0000000000000000)
    negative_zero = Binary64Value(0x8000000000000000)

    assert (
        module.owner_bound_binary64_equal(
            positive_zero,
            negative_zero,
            policy,
        )
        is True
    )


def test_same_signed_infinities_equal_and_opposite_signs_conflict() -> None:
    module = _module()
    policy = _resolved_policy()

    positive_infinity = Binary64Value(0x7FF0000000000000)
    negative_infinity = Binary64Value(0xFFF0000000000000)

    assert (
        module.owner_bound_binary64_equal(
            positive_infinity,
            Binary64Value(0x7FF0000000000000),
            policy,
        )
        is True
    )
    assert (
        module.owner_bound_binary64_equal(
            negative_infinity,
            Binary64Value(0xFFF0000000000000),
            policy,
        )
        is True
    )
    assert (
        module.owner_bound_binary64_equal(
            positive_infinity,
            negative_infinity,
            policy,
        )
        is False
    )


def test_nan_is_never_equal_including_same_payload() -> None:
    module = _module()
    policy = _resolved_policy()

    first = Binary64Value(0x7FF8000000000001)
    same_payload = Binary64Value(0x7FF8000000000001)
    different_payload = Binary64Value(0x7FF8000000000002)

    assert (
        module.owner_bound_binary64_equal(
            first,
            same_payload,
            policy,
        )
        is False
    )
    assert (
        module.owner_bound_binary64_equal(
            first,
            different_payload,
            policy,
        )
        is False
    )


def test_finite_and_nonfinite_values_are_not_equal() -> None:
    module = _module()
    policy = _resolved_policy()

    finite = Binary64Value(0x3FF0000000000000)
    positive_infinity = Binary64Value(0x7FF0000000000000)
    nan_value = Binary64Value(0x7FF8000000000001)

    assert (
        module.owner_bound_binary64_equal(
            finite,
            positive_infinity,
            policy,
        )
        is False
    )
    assert (
        module.owner_bound_binary64_equal(
            finite,
            nan_value,
            policy,
        )
        is False
    )


def test_json_binary64_uses_same_finite_signed_zero_rule() -> None:
    module = _module()
    policy = _resolved_policy()

    positive_zero = JsonBinary64Value(0x0000000000000000)
    negative_zero = JsonBinary64Value(0x8000000000000000)
    one = JsonBinary64Value(0x3FF0000000000000)
    two = JsonBinary64Value(0x4000000000000000)

    assert (
        module.owner_bound_binary64_equal(
            positive_zero,
            negative_zero,
            policy,
        )
        is True
    )
    assert module.owner_bound_binary64_equal(one, one, policy) is True
    assert module.owner_bound_binary64_equal(one, two, policy) is False


def test_binary64_carrier_kinds_must_match_exactly() -> None:
    module = _module()
    policy = _resolved_policy()

    with pytest.raises((TypeError, ValueError)):
        module.owner_bound_binary64_equal(
            Binary64Value(0x3FF0000000000000),
            JsonBinary64Value(0x3FF0000000000000),
            policy,
        )


@pytest.mark.parametrize(
    "left,right",
    (
        (1.0, 1.0),
        (1, 1),
        (True, True),
        (
            Binary64Value(0x3FF0000000000000),
            1.0,
        ),
    ),
)
def test_native_values_and_mixed_carriers_fail_closed(
    left: object,
    right: object,
) -> None:
    module = _module()
    policy = _resolved_policy()

    with pytest.raises((TypeError, ValueError)):
        module.owner_bound_binary64_equal(left, right, policy)


def test_comparator_requires_exact_resolved_policy_carrier() -> None:
    module = _module()

    left = Binary64Value(0x3FF0000000000000)
    right = Binary64Value(0x3FF0000000000000)

    for invalid_policy in (
        None,
        _canonical_authority(),
        object(),
    ):
        with pytest.raises((TypeError, ValueError)):
            module.owner_bound_binary64_equal(
                left,
                right,
                invalid_policy,
            )


def test_reconstructed_policy_carrier_with_reconstructed_authority_fails_closed() -> None:
    module = _module()

    reconstructed_authority = replace(_canonical_authority())
    reconstructed_policy = module.NormalizedRecordEqualityPolicy(
        reconstructed_authority
    )

    with pytest.raises((TypeError, ValueError)):
        module.owner_bound_binary64_equal(
            Binary64Value(0x3FF0000000000000),
            Binary64Value(0x3FF0000000000000),
            reconstructed_policy,
        )


def test_module_does_not_modify_generic_typed_equality_or_execute_primitives() -> None:
    module = _module()

    prohibited = (
        "exact_typed_equal",
        "classify_duplicate_groups",
        "evaluate",
        "execute",
        "dispatch",
        "resource",
        "reconciliation",
    )

    public_names = tuple(name.lower() for name in module.__all__)

    assert all(
        token not in name
        for token in prohibited
        for name in public_names
    )
