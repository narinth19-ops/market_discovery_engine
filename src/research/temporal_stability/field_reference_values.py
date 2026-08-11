"""Immutable typed carriers for A7 field-reference configuration values."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


__all__ = (
    "FieldReferenceForm",
    "FieldReferenceSequenceValue",
    "OriginQualifiedFieldReference",
    "UnqualifiedFieldReference",
)


class FieldReferenceForm(str, Enum):
    UNQUALIFIED_FIELD_REFERENCE = "UNQUALIFIED_FIELD_REFERENCE"
    ORIGIN_QUALIFIED_FIELD_REFERENCE = "ORIGIN_QUALIFIED_FIELD_REFERENCE"


def _require_exact_nonempty_utf8_string(
    value: object,
    field_name: str,
) -> str:
    if type(value) is not str:
        raise TypeError(f"{field_name} must be an exact str")
    if not value:
        raise ValueError(f"{field_name} must be nonempty")
    try:
        value.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise ValueError(
            f"{field_name} must be valid UTF-8"
        ) from error
    return value


@dataclass(frozen=True)
class UnqualifiedFieldReference:
    display_name: str

    def __post_init__(self) -> None:
        _require_exact_nonempty_utf8_string(
            self.display_name,
            "display_name",
        )

    @property
    def form(self) -> FieldReferenceForm:
        return FieldReferenceForm.UNQUALIFIED_FIELD_REFERENCE


@dataclass(frozen=True)
class OriginQualifiedFieldReference:
    origin_alias: str
    origin_field_name: str

    def __post_init__(self) -> None:
        _require_exact_nonempty_utf8_string(
            self.origin_alias,
            "origin_alias",
        )
        _require_exact_nonempty_utf8_string(
            self.origin_field_name,
            "origin_field_name",
        )

    @property
    def form(self) -> FieldReferenceForm:
        return FieldReferenceForm.ORIGIN_QUALIFIED_FIELD_REFERENCE


@dataclass(frozen=True)
class FieldReferenceSequenceValue:
    references: tuple[
        UnqualifiedFieldReference | OriginQualifiedFieldReference,
        ...,
    ]

    def __post_init__(self) -> None:
        if type(self.references) is not tuple:
            raise TypeError("references must be an exact tuple")
        if not self.references:
            raise ValueError("references must be nonempty")

        allowed_types = {
            UnqualifiedFieldReference,
            OriginQualifiedFieldReference,
        }

        if any(
            type(reference) not in allowed_types
            for reference in self.references
        ):
            raise TypeError(
                "references must contain exact field-reference carriers"
            )

        if len(set(self.references)) != len(self.references):
            raise ValueError(
                "references must contain unique exact members"
            )
