"""Owner-bound Binary64 equality policy for A7 execution."""

from __future__ import annotations

from dataclasses import dataclass
import struct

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


__all__ = (
    "NormalizedRecordEqualityPolicy",
    "resolve_normalized_record_equality_policy",
    "owner_bound_binary64_equal",
)


_BINARY64_EXPONENT_MASK = 0x7FF0000000000000
_BINARY64_FRACTION_MASK = 0x000FFFFFFFFFFFFF
_BINARY64_SIGN_MASK = 0x8000000000000000
_BINARY64_ABSOLUTE_MASK = 0x7FFFFFFFFFFFFFFF


def _canonical_normalized_record_equality_authority(
) -> NormativeAuthorityReference:
    contract = get_primitive_contract(
        PrimitiveId.CLASSIFY_DUPLICATE_GROUPS
    )
    parameter = next(
        item
        for item in contract.ordered_parameters
        if item.name == "signed_zero_policy"
    )
    authority = parameter.authority_reference

    if type(authority) is not NormativeAuthorityReference:
        raise TypeError(
            "signed_zero_policy authority must be an exact "
            "NormativeAuthorityReference"
        )

    return authority


@dataclass(frozen=True)
class NormalizedRecordEqualityPolicy:
    authority_reference: NormativeAuthorityReference

    def __post_init__(self) -> None:
        if type(self.authority_reference) is not NormativeAuthorityReference:
            raise TypeError(
                "authority_reference must be an exact "
                "NormativeAuthorityReference"
            )


def resolve_normalized_record_equality_policy(
    authority_reference: NormativeAuthorityReference,
) -> NormalizedRecordEqualityPolicy:
    if type(authority_reference) is not NormativeAuthorityReference:
        raise TypeError(
            "authority_reference must be an exact "
            "NormativeAuthorityReference"
        )

    canonical = _canonical_normalized_record_equality_authority()

    if authority_reference is not canonical:
        raise ValueError(
            "authority_reference is not the canonical normalized-record "
            "equality authority"
        )

    return NormalizedRecordEqualityPolicy(
        authority_reference=canonical,
    )


def _validate_policy(
    policy: NormalizedRecordEqualityPolicy,
) -> NormativeAuthorityReference:
    if type(policy) is not NormalizedRecordEqualityPolicy:
        raise TypeError(
            "policy must be an exact NormalizedRecordEqualityPolicy"
        )

    canonical = _canonical_normalized_record_equality_authority()

    if policy.authority_reference is not canonical:
        raise ValueError(
            "policy is not bound to the canonical normalized-record "
            "equality authority"
        )

    return canonical


def _is_nan_bits(bits: int) -> bool:
    return (
        bits & _BINARY64_EXPONENT_MASK
    ) == _BINARY64_EXPONENT_MASK and (
        bits & _BINARY64_FRACTION_MASK
    ) != 0


def _is_infinity_bits(bits: int) -> bool:
    return (
        bits & _BINARY64_ABSOLUTE_MASK
    ) == _BINARY64_EXPONENT_MASK


def _is_zero_bits(bits: int) -> bool:
    return (
        bits & _BINARY64_ABSOLUTE_MASK
    ) == 0


def _binary64_bits_to_float(bits: int) -> float:
    return struct.unpack(
        ">d",
        bits.to_bytes(8, byteorder="big", signed=False),
    )[0]


def _normalized_record_binary64_equal(
    left_bits: int,
    right_bits: int,
) -> bool:
    if _is_nan_bits(left_bits) or _is_nan_bits(right_bits):
        return False

    if _is_zero_bits(left_bits) and _is_zero_bits(right_bits):
        return True

    if _is_infinity_bits(left_bits) or _is_infinity_bits(right_bits):
        return left_bits == right_bits

    return (
        _binary64_bits_to_float(left_bits)
        == _binary64_bits_to_float(right_bits)
    )


def owner_bound_binary64_equal(
    left: Binary64Value | JsonBinary64Value,
    right: Binary64Value | JsonBinary64Value,
    policy: NormalizedRecordEqualityPolicy,
) -> bool:
    _validate_policy(policy)

    if type(left) is not type(right):
        raise TypeError(
            "left and right must have the same exact Binary64 carrier kind"
        )

    if type(left) not in {
        Binary64Value,
        JsonBinary64Value,
    }:
        raise TypeError(
            "left and right must be exact Binary64 execution values"
        )

    return _normalized_record_binary64_equal(
        left.bits,
        right.bits,
    )
