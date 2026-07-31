from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class SourceCategory(str, Enum):
    PHYSICAL_IMMUTABLE_INPUT = "PHYSICAL_IMMUTABLE_INPUT"
    DERIVED_STUDY_OUTPUT = "DERIVED_STUDY_OUTPUT"
    CONTRACT_DOCUMENT = "CONTRACT_DOCUMENT"
    RAW_BYTE_OUTPUT = "RAW_BYTE_OUTPUT"
    RUNTIME_OBSERVATION = "RUNTIME_OBSERVATION"
    EXTERNAL_EVIDENCE = "EXTERNAL_EVIDENCE"


class A1FailureCode(str, Enum):
    AUTHORITY_FAILURE = "AUTHORITY_FAILURE"
    ENCODING_FAILURE = "ENCODING_FAILURE"
    SCHEMA_FAILURE = "SCHEMA_FAILURE"
    VALUE_FAILURE = "VALUE_FAILURE"
    CARDINALITY_FAILURE = "CARDINALITY_FAILURE"
    CONFLICT_FAILURE = "CONFLICT_FAILURE"
    PROVENANCE_FAILURE = "PROVENANCE_FAILURE"
    UNSUPPORTED_EVIDENCE = "UNSUPPORTED_EVIDENCE"
    CONTRACT_UNAVAILABLE = "CONTRACT_UNAVAILABLE"
    NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS = (
        "NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS"
    )
    AUTHENTICATION_FAILURE = "AUTHENTICATION_FAILURE"
    BINDING_FAILURE = "BINDING_FAILURE"


class A1FailureScope(str, Enum):
    AUTHORITY = "AUTHORITY"
    CONTRACT = "CONTRACT"
    STUDY = "STUDY"
    DATASET = "DATASET"
    ROW = "ROW"
    ACQUISITION = "ACQUISITION"
    OFFICIAL_RELEASE = "OFFICIAL_RELEASE"


def _require_nonempty(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name} must be a non-empty string")


def _require_nonempty_tuple(
    values: tuple[str, ...],
    field_name: str,
) -> None:
    if not isinstance(values, tuple):
        raise TypeError(f"{field_name} must be a tuple")
    if any(not isinstance(value, str) or not value for value in values):
        raise ValueError(f"{field_name} must contain non-empty strings")
    if len(set(values)) != len(values):
        raise ValueError(f"{field_name} must not contain duplicates")


@dataclass(frozen=True)
class AuthorityBinding:
    authority_type: str
    producer: str
    schema_version: int
    identity_bearing: bool

    def __post_init__(self) -> None:
        _require_nonempty(self.authority_type, "authority_type")
        _require_nonempty(self.producer, "producer")
        if not isinstance(self.schema_version, int) or self.schema_version < 1:
            raise ValueError("schema_version must be a positive integer")
        if not isinstance(self.identity_bearing, bool):
            raise TypeError("identity_bearing must be a boolean")


@dataclass(frozen=True)
class FieldContract:
    name: str
    logical_type: str
    nullable: bool = False

    def __post_init__(self) -> None:
        _require_nonempty(self.name, "name")
        _require_nonempty(self.logical_type, "logical_type")
        if not isinstance(self.nullable, bool):
            raise TypeError("nullable must be a boolean")


@dataclass(frozen=True)
class DatasetContract:
    grain: tuple[str, ...]
    key: tuple[str, ...]
    ordering: tuple[str, ...]
    expected_cardinality: int | None = None

    def __post_init__(self) -> None:
        _require_nonempty_tuple(self.grain, "grain")
        _require_nonempty_tuple(self.key, "key")
        _require_nonempty_tuple(self.ordering, "ordering")
        if self.expected_cardinality is not None and (
            not isinstance(self.expected_cardinality, int)
            or self.expected_cardinality < 0
        ):
            raise ValueError(
                "expected_cardinality must be a non-negative integer or None"
            )


@dataclass(frozen=True)
class LogicalViewContract:
    view_id: str
    canonical_name: str
    input_contract_ids: tuple[str, ...]
    persisted: bool = False
    scientific_authority: bool = False

    def __post_init__(self) -> None:
        _require_nonempty(self.view_id, "view_id")
        _require_nonempty(self.canonical_name, "canonical_name")
        _require_nonempty_tuple(self.input_contract_ids, "input_contract_ids")
        if self.persisted is not False:
            raise ValueError("A1 logical views must not be persisted")
        if self.scientific_authority is not False:
            raise ValueError(
                "A1 logical views must not create scientific authority"
            )


@dataclass(frozen=True)
class SourceContract:
    contract_id: str
    canonical_name: str
    category: SourceCategory
    authority: AuthorityBinding
    persisted: bool
    in_scientific_identity: bool
    in_run_identity: bool
    in_child_package_identity: bool

    def __post_init__(self) -> None:
        _require_nonempty(self.contract_id, "contract_id")
        _require_nonempty(self.canonical_name, "canonical_name")
        if not isinstance(self.category, SourceCategory):
            raise TypeError("category must be a SourceCategory")
        if not isinstance(self.authority, AuthorityBinding):
            raise TypeError("authority must be an AuthorityBinding")
        for field_name in (
            "persisted",
            "in_scientific_identity",
            "in_run_identity",
            "in_child_package_identity",
        ):
            if not isinstance(getattr(self, field_name), bool):
                raise TypeError(f"{field_name} must be a boolean")


@dataclass(frozen=True)
class ManifestRole:
    filename: str
    package_scope: str
    interchangeable: bool = False

    def __post_init__(self) -> None:
        _require_nonempty(self.filename, "filename")
        _require_nonempty(self.package_scope, "package_scope")
        if self.interchangeable is not False:
            raise ValueError("A1 manifest roles are not interchangeable")
