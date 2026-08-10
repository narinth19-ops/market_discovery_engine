"""Immutable scalar and JSON runtime values for A7 primitive execution."""

from __future__ import annotations

from dataclasses import dataclass
import re


__all__ = (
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


_SHA256_HEX = re.compile(r"[0-9a-f]{64}\Z")
_BINARY64_MAX_BITS = (1 << 64) - 1
_BINARY64_EXPONENT_MASK = 0x7FF0000000000000


def _require_exact_bool(value: object, field_name: str) -> bool:
    if type(value) is not bool:
        raise TypeError(f"{field_name} must be an exact bool")
    return value


def _require_exact_int(value: object, field_name: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{field_name} must be an exact int")
    return value


def _require_exact_string(value: object, field_name: str) -> str:
    if type(value) is not str:
        raise TypeError(f"{field_name} must be an exact str")
    try:
        value.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise ValueError(f"{field_name} must be valid UTF-8") from error
    return value


def _require_binary64_bits(value: object, field_name: str) -> int:
    bits = _require_exact_int(value, field_name)
    if bits < 0 or bits > _BINARY64_MAX_BITS:
        raise ValueError(f"{field_name} must be an unsigned 64-bit value")
    return bits


def _binary64_is_finite(bits: int) -> bool:
    return (bits & _BINARY64_EXPONENT_MASK) != _BINARY64_EXPONENT_MASK


@dataclass(frozen=True)
class BooleanValue:
    value: bool

    def __post_init__(self) -> None:
        _require_exact_bool(self.value, "value")


@dataclass(frozen=True)
class IntegerValue:
    value: int

    def __post_init__(self) -> None:
        _require_exact_int(self.value, "value")


@dataclass(frozen=True)
class Binary64Value:
    bits: int

    def __post_init__(self) -> None:
        _require_binary64_bits(self.bits, "bits")


@dataclass(frozen=True)
class Utf8StringValue:
    value: str

    def __post_init__(self) -> None:
        _require_exact_string(self.value, "value")


@dataclass(frozen=True)
class EnumValue:
    value: str

    def __post_init__(self) -> None:
        _require_exact_string(self.value, "value")


@dataclass(frozen=True)
class RawBytesValue:
    value: bytes

    def __post_init__(self) -> None:
        if type(self.value) is not bytes:
            raise TypeError("value must be exact bytes")


@dataclass(frozen=True)
class Sha256HexValue:
    value: str

    def __post_init__(self) -> None:
        value = _require_exact_string(self.value, "value")
        if _SHA256_HEX.fullmatch(value) is None:
            raise ValueError("value must be lowercase SHA-256 hex")


@dataclass(frozen=True)
class JsonNullValue:
    pass


@dataclass(frozen=True)
class JsonBooleanValue:
    value: bool

    def __post_init__(self) -> None:
        _require_exact_bool(self.value, "value")


@dataclass(frozen=True)
class JsonIntegerValue:
    value: int

    def __post_init__(self) -> None:
        _require_exact_int(self.value, "value")


@dataclass(frozen=True)
class JsonBinary64Value:
    bits: int

    def __post_init__(self) -> None:
        bits = _require_binary64_bits(self.bits, "bits")
        if not _binary64_is_finite(bits):
            raise ValueError("JSON_BINARY64 must be finite")


@dataclass(frozen=True)
class JsonStringValue:
    value: str

    def __post_init__(self) -> None:
        _require_exact_string(self.value, "value")


def _is_exact_json_value(value: object) -> bool:
    return type(value) in {
        JsonNullValue,
        JsonBooleanValue,
        JsonIntegerValue,
        JsonBinary64Value,
        JsonStringValue,
        JsonArrayValue,
        JsonObjectValue,
    }


@dataclass(frozen=True)
class JsonArrayValue:
    items: tuple[object, ...]

    def __post_init__(self) -> None:
        if type(self.items) is not tuple:
            raise TypeError("items must be an exact tuple")
        if any(not _is_exact_json_value(item) for item in self.items):
            raise TypeError("items must contain exact JSON execution values")


@dataclass(frozen=True)
class JsonObjectValue:
    items: tuple[tuple[str, object], ...]

    def __post_init__(self) -> None:
        if type(self.items) is not tuple:
            raise TypeError("items must be an exact tuple")

        observed_keys: set[str] = set()

        for entry in self.items:
            if type(entry) is not tuple or len(entry) != 2:
                raise TypeError("items must contain exact two-item tuples")

            key, value = entry
            _require_exact_string(key, "JSON object key")

            if key in observed_keys:
                raise ValueError("JSON object keys must be unique")
            observed_keys.add(key)

            if not _is_exact_json_value(value):
                raise TypeError(
                    "JSON object values must be exact JSON execution values"
                )
