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


def _require_exact_int(value: object, field_name: str) -> int:
    if type(value) is not int:
        raise ValueError(f"{field_name} must be an exact integer")
    return value


@dataclass(frozen=True)
class AuthorityBinding:
    authority_type: str
    producer: str
    a1_contract_version: int
    source_schema_version: int | None
    identity_bearing: bool

    def __post_init__(self) -> None:
        _require_nonempty(self.authority_type, "authority_type")
        _require_nonempty(self.producer, "producer")
        if (
            not isinstance(self.a1_contract_version, int)
            or self.a1_contract_version < 1
        ):
            raise ValueError("a1_contract_version must be a positive integer")
        if self.source_schema_version is not None and (
            not isinstance(self.source_schema_version, int)
            or self.source_schema_version < 1
        ):
            raise ValueError(
                "source_schema_version must be a positive integer or None"
            )
        if not isinstance(self.identity_bearing, bool):
            raise TypeError("identity_bearing must be a boolean")


@dataclass(frozen=True)
class FieldContract:
    ordinal: int
    name: str
    physical_type: str
    scalar_domain: str
    lexical_grammar: str
    nullable: bool = False
    finite_policy: str = "NOT_APPLICABLE"
    enum_values: tuple[str, ...] = ()
    range_constraint: str | None = None

    def __post_init__(self) -> None:
        if type(self.ordinal) is not int or self.ordinal < 1:
            raise ValueError("ordinal must be a positive integer")
        _require_nonempty(self.name, "name")
        _require_nonempty(self.physical_type, "physical_type")
        _require_nonempty(self.scalar_domain, "scalar_domain")
        _require_nonempty(self.lexical_grammar, "lexical_grammar")
        if not isinstance(self.nullable, bool):
            raise TypeError("nullable must be a boolean")
        _require_nonempty(self.finite_policy, "finite_policy")
        if self.finite_policy not in {
            "NOT_APPLICABLE",
            "FINITE_ONLY",
            "FINITE_OR_NULL",
            "DECLARED_STATE_COMPATIBLE",
        }:
            raise ValueError("finite_policy is not supported")
        _require_nonempty_tuple(self.enum_values, "enum_values")
        if self.scalar_domain == "Enum" and not self.enum_values:
            raise ValueError("Enum fields require a non-empty enum inventory")
        if self.scalar_domain != "Enum" and self.enum_values:
            raise ValueError("non-Enum fields must not declare enum values")
        if self.range_constraint is not None:
            _require_nonempty(self.range_constraint, "range_constraint")


@dataclass(frozen=True)
class DatasetContract:
    grain: tuple[str, ...]
    key: tuple[str, ...]
    ordering: tuple[str, ...]
    expected_cardinality: int | None = None
    duplicate_policy: str = "REJECT"
    missing_policy: str = "REJECT"
    extra_policy: str = "REJECT"

    def __post_init__(self) -> None:
        _require_nonempty_tuple(self.grain, "grain")
        _require_nonempty_tuple(self.key, "key")
        _require_nonempty_tuple(self.ordering, "ordering")
        if self.expected_cardinality is not None and (
            type(self.expected_cardinality) is not int
            or self.expected_cardinality < 0
        ):
            raise ValueError(
                "expected_cardinality must be a non-negative integer or None"
            )
        _require_nonempty(self.duplicate_policy, "duplicate_policy")
        _require_nonempty(self.missing_policy, "missing_policy")
        _require_nonempty(self.extra_policy, "extra_policy")
        if self.duplicate_policy != "REJECT_IDENTICAL_AND_CONFLICTING":
            raise ValueError("duplicate_policy is not supported")
        if self.missing_policy != "REJECT":
            raise ValueError("missing_policy is not supported")
        if self.extra_policy != "REJECT":
            raise ValueError("extra_policy is not supported")


@dataclass(frozen=True)
class SerializationContract:
    encoding: str
    bom_policy: str
    newline_policy: str
    final_newline: bool

    def __post_init__(self) -> None:
        _require_nonempty(self.encoding, "encoding")
        _require_nonempty(self.bom_policy, "bom_policy")
        _require_nonempty(self.newline_policy, "newline_policy")
        if self.encoding != "UTF-8":
            raise ValueError("encoding is not supported")
        if self.bom_policy != "PROHIBITED":
            raise ValueError("bom_policy is not supported")
        if self.newline_policy != "LF":
            raise ValueError("newline_policy is not supported")
        if not isinstance(self.final_newline, bool):
            raise TypeError("final_newline must be a boolean")


@dataclass(frozen=True)
class PhysicalSchemaContract:
    format: str
    fields: tuple[FieldContract, ...]
    dataset: DatasetContract
    serialization: SerializationContract

    def __post_init__(self) -> None:
        if self.format not in {"CSV", "JSON"}:
            raise ValueError("format must be CSV or JSON")
        if not isinstance(self.fields, tuple) or not self.fields:
            raise ValueError("fields must be a non-empty tuple")
        if any(not isinstance(field, FieldContract) for field in self.fields):
            raise TypeError("fields must contain FieldContract values")
        expected_ordinals = tuple(range(1, len(self.fields) + 1))
        if tuple(field.ordinal for field in self.fields) != expected_ordinals:
            raise ValueError("field ordinals must be contiguous and ordered")
        if len({field.name for field in self.fields}) != len(self.fields):
            raise ValueError("field names must be unique")
        if not isinstance(self.dataset, DatasetContract):
            raise TypeError("dataset must be a DatasetContract")
        if not isinstance(self.serialization, SerializationContract):
            raise TypeError("serialization must be a SerializationContract")
        field_names = tuple(field.name for field in self.fields)
        if self.format == "JSON":
            if self.dataset.grain != ("document",):
                raise ValueError("JSON dataset grain must be document")
            if self.dataset.key != ("document",):
                raise ValueError("JSON dataset key must be document")
            if self.dataset.ordering != ("RFC 8785 object-key order",):
                raise ValueError("JSON dataset ordering is not supported")
        else:
            for field_name in self.dataset.grain + self.dataset.key:
                if field_name not in field_names:
                    raise ValueError(
                        "dataset grain and key fields must exist in physical fields"
                    )
            if self.dataset.ordering != ("source row order; non-scientific",):
                for rule in self.dataset.ordering:
                    suffix = " ascending"
                    if not rule.endswith(suffix):
                        raise ValueError("dataset ordering rule is not supported")
                    label = rule.removesuffix(suffix).replace(" ", "_")
                    if label in field_names:
                        continue
                    key_matches = tuple(
                        name
                        for name in self.dataset.key
                        if name.startswith(f"{label}_")
                    )
                    matches = key_matches or tuple(
                        name
                        for name in field_names
                        if name.startswith(f"{label}_")
                    )
                    if len(matches) != 1:
                        raise ValueError(
                            "dataset ordering field must resolve to a physical field"
                        )


class LogicalViewOperation(str, Enum):
    FILTER = "FILTER"
    INNER_JOIN = "INNER_JOIN"


class LogicalViewEquality(str, Enum):
    EXACT_TYPED_EQUALITY = "EXACT_TYPED_EQUALITY"


class LogicalViewFilterOperator(str, Enum):
    EXACT_EQUAL = "EXACT_EQUAL"


class LogicalViewJoinKind(str, Enum):
    INNER = "INNER"


class LogicalViewOutputPolicy(str, Enum):
    PRESERVE_ALL_LEFT_SOURCE_FIELDS = "PRESERVE_ALL_LEFT_SOURCE_FIELDS"


class LogicalViewOrderingDirection(str, Enum):
    ASCENDING = "ASCENDING"


class LogicalViewOrderingMode(str, Enum):
    LEXICAL = "LEXICAL"
    ORDINAL_MAPPING = "ORDINAL_MAPPING"


class LogicalViewNullPolicy(str, Enum):
    NOT_APPLICABLE = "NOT_APPLICABLE"
    FIRST = "FIRST"


class LogicalViewDuplicateAction(str, Enum):
    REJECT = "REJECT"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class LogicalViewIdentityPayload(str, Enum):
    ORDERED_CANDIDATE_IDENTITIES = "ORDERED_CANDIDATE_IDENTITIES"
    ORDERED_COMPLETE_OUTPUT_ROWS = "ORDERED_COMPLETE_OUTPUT_ROWS"


class LogicalViewInputKind(str, Enum):
    PHYSICAL_SOURCE = "PHYSICAL_SOURCE"
    LOGICAL_VIEW = "LOGICAL_VIEW"


class LogicalViewOutputPayloadKind(str, Enum):
    ORDERED_IDENTITY_ARRAY = "ORDERED_IDENTITY_ARRAY"
    ORDERED_COMPLETE_ROWS = "ORDERED_COMPLETE_ROWS"


class LogicalViewScalarKind(str, Enum):
    UTF8_STRING = "UTF8_STRING"
    BOOLEAN = "BOOLEAN"
    INTEGER = "INTEGER"
    FINITE_BINARY64 = "FINITE_BINARY64"
    NULL = "NULL"
    IMMUTABLE_JSON = "IMMUTABLE_JSON"


class LogicalViewScalarValueRepresentation(str, Enum):
    UTF8_STRING_VALUE = "UTF8_STRING_VALUE"
    JSON_BOOLEAN = "JSON_BOOLEAN"
    CANONICAL_BASE10_INTEGER_TEXT = "CANONICAL_BASE10_INTEGER_TEXT"
    IEEE754_BINARY64_BIG_ENDIAN_16_LOWERCASE_HEX = (
        "IEEE754_BINARY64_BIG_ENDIAN_16_LOWERCASE_HEX"
    )
    NO_VALUE = "NO_VALUE"
    RECURSIVE_TAGGED_IMMUTABLE_JSON = "RECURSIVE_TAGGED_IMMUTABLE_JSON"


@dataclass(frozen=True)
class LogicalViewScalarEncodingContract:
    scalar_kind: LogicalViewScalarKind
    tag_field: str
    tagged_fields: tuple[str, ...]
    value_representation: LogicalViewScalarValueRepresentation
    value_field: str | None
    value_pattern: str | None
    allow_untagged: bool
    allow_native_json_number: bool
    byte_order: str | None = None
    preserve_signed_zero: bool = False
    prohibit_nonfinite: bool = False
    allow_decimal_binary64: bool = False
    recursive_typed_values: bool = False
    array_order_preserved: bool = False
    array_type_tag: str | None = None
    array_tagged_fields: tuple[str, ...] = ()
    object_type_tag: str | None = None
    object_tagged_fields: tuple[str, ...] = ()
    object_representation: str | None = None
    object_pair_fields: tuple[str, ...] = ()
    object_key_order: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.scalar_kind, LogicalViewScalarKind):
            raise TypeError("scalar_kind must be a LogicalViewScalarKind")
        _require_nonempty(self.tag_field, "tag_field")
        if self.tag_field != "type":
            raise ValueError("tag_field must be type")
        _require_nonempty_tuple(self.tagged_fields, "tagged_fields")
        if not isinstance(
            self.value_representation,
            LogicalViewScalarValueRepresentation,
        ):
            raise TypeError("value_representation must be closed")
        for field_name in (
            "allow_untagged",
            "allow_native_json_number",
            "preserve_signed_zero",
            "prohibit_nonfinite",
            "allow_decimal_binary64",
            "recursive_typed_values",
            "array_order_preserved",
        ):
            if not isinstance(getattr(self, field_name), bool):
                raise TypeError(f"{field_name} must be a boolean")
        if self.allow_untagged or self.allow_native_json_number:
            raise ValueError("scalar identities must be tagged and non-native")
        if self.allow_decimal_binary64:
            raise ValueError("decimal binary64 identity is prohibited")

        expected_fields = (
            ("type",)
            if self.scalar_kind is LogicalViewScalarKind.NULL
            else ("type", "value")
        )
        if self.tagged_fields != expected_fields:
            raise ValueError("tagged field inventory is not canonical")
        if self.scalar_kind is LogicalViewScalarKind.NULL:
            if (
                self.value_representation
                is not LogicalViewScalarValueRepresentation.NO_VALUE
                or self.value_field is not None
                or self.value_pattern is not None
            ):
                raise ValueError("NULL must contain only its type tag")
        elif self.value_field != "value":
            raise ValueError("non-null scalar encodings require the value field")

        if self.scalar_kind is LogicalViewScalarKind.UTF8_STRING:
            if (
                self.value_representation
                is not LogicalViewScalarValueRepresentation.UTF8_STRING_VALUE
                or self.value_pattern is not None
            ):
                raise ValueError("UTF8_STRING representation is not canonical")
        elif self.scalar_kind is LogicalViewScalarKind.BOOLEAN:
            if (
                self.value_representation
                is not LogicalViewScalarValueRepresentation.JSON_BOOLEAN
                or self.value_pattern is not None
            ):
                raise ValueError("BOOLEAN representation is not canonical")
        elif self.scalar_kind is LogicalViewScalarKind.INTEGER:
            if (
                self.value_representation
                is not LogicalViewScalarValueRepresentation.CANONICAL_BASE10_INTEGER_TEXT
                or self.value_pattern != "-?(0|[1-9][0-9]*)"
            ):
                raise ValueError("INTEGER representation is not canonical")
        elif self.scalar_kind is LogicalViewScalarKind.FINITE_BINARY64:
            if (
                self.value_representation
                is not LogicalViewScalarValueRepresentation.IEEE754_BINARY64_BIG_ENDIAN_16_LOWERCASE_HEX
                or self.value_pattern != "[0-9a-f]{16}"
                or self.byte_order != "BIG_ENDIAN"
                or not self.preserve_signed_zero
                or not self.prohibit_nonfinite
            ):
                raise ValueError("FINITE_BINARY64 representation is not canonical")
        elif self.scalar_kind is LogicalViewScalarKind.IMMUTABLE_JSON:
            if (
                self.value_representation
                is not LogicalViewScalarValueRepresentation.RECURSIVE_TAGGED_IMMUTABLE_JSON
                or self.value_pattern is not None
                or not self.recursive_typed_values
                or not self.array_order_preserved
                or self.array_type_tag != "ARRAY"
                or self.array_tagged_fields != ("type", "items")
                or self.object_type_tag != "OBJECT"
                or self.object_tagged_fields != ("type", "items")
                or self.object_representation != "ORDERED_KEY_VALUE_PAIR_ARRAY"
                or self.object_pair_fields != ("key", "typed_value")
                or self.object_key_order != "A1_3_VALIDATED_IMMUTABLE_JSON_ORDER"
            ):
                raise ValueError("IMMUTABLE_JSON representation is not canonical")
        if self.scalar_kind is not LogicalViewScalarKind.FINITE_BINARY64 and (
            self.byte_order is not None
            or self.preserve_signed_zero
            or self.prohibit_nonfinite
        ):
            raise ValueError("binary64 metadata is forbidden for other scalar kinds")
        if self.scalar_kind is not LogicalViewScalarKind.IMMUTABLE_JSON and (
            self.recursive_typed_values
            or self.array_order_preserved
            or self.array_type_tag is not None
            or self.array_tagged_fields
            or self.object_type_tag is not None
            or self.object_tagged_fields
            or self.object_representation is not None
            or self.object_pair_fields
            or self.object_key_order is not None
        ):
            raise ValueError("recursive JSON metadata is forbidden for scalar values")


@dataclass(frozen=True)
class LogicalViewFilterContract:
    input_id: str
    field: str
    operator: LogicalViewFilterOperator
    value: str | int | bool | None

    def __post_init__(self) -> None:
        _require_nonempty(self.input_id, "input_id")
        _require_nonempty(self.field, "field")
        if not isinstance(self.operator, LogicalViewFilterOperator):
            raise TypeError("operator must be a LogicalViewFilterOperator")
        if not isinstance(self.value, (str, int, bool, type(None))):
            raise TypeError("filter value must be an immutable typed scalar")


@dataclass(frozen=True)
class LogicalViewJoinContract:
    left_input_id: str
    right_input_id: str
    left_field: str
    right_field: str
    join_kind: LogicalViewJoinKind
    equality: LogicalViewEquality
    filter_right_side_only: bool

    def __post_init__(self) -> None:
        for field_name in (
            "left_input_id",
            "right_input_id",
            "left_field",
            "right_field",
        ):
            _require_nonempty(getattr(self, field_name), field_name)
        if not isinstance(self.join_kind, LogicalViewJoinKind):
            raise TypeError("join_kind must be a LogicalViewJoinKind")
        if not isinstance(self.equality, LogicalViewEquality):
            raise TypeError("equality must be a LogicalViewEquality")
        if not isinstance(self.filter_right_side_only, bool):
            raise TypeError("filter_right_side_only must be a boolean")


@dataclass(frozen=True)
class LogicalViewOrderingTerm:
    field: str
    direction: LogicalViewOrderingDirection
    nulls: LogicalViewNullPolicy
    mode: LogicalViewOrderingMode
    ordinal_mapping: tuple[tuple[str, int], ...] = ()

    def __post_init__(self) -> None:
        _require_nonempty(self.field, "field")
        if not isinstance(self.direction, LogicalViewOrderingDirection):
            raise TypeError("direction must be a LogicalViewOrderingDirection")
        if not isinstance(self.nulls, LogicalViewNullPolicy):
            raise TypeError("nulls must be a LogicalViewNullPolicy")
        if not isinstance(self.mode, LogicalViewOrderingMode):
            raise TypeError("mode must be a LogicalViewOrderingMode")
        if not isinstance(self.ordinal_mapping, tuple):
            raise TypeError("ordinal_mapping must be a tuple")
        keys: list[str] = []
        ordinals: list[int] = []
        for item in self.ordinal_mapping:
            if not isinstance(item, tuple) or len(item) != 2:
                raise TypeError("ordinal mappings must be key-ordinal tuples")
            key, ordinal = item
            _require_nonempty(key, "ordinal_mapping key")
            _require_exact_int(ordinal, "ordinal_mapping ordinal")
            if ordinal < 1:
                raise ValueError("ordinal_mapping ordinals must be positive")
            keys.append(key)
            ordinals.append(ordinal)
        if len(set(keys)) != len(keys) or ordinals != list(
            range(1, len(ordinals) + 1)
        ):
            raise ValueError("ordinal_mapping must be unique and contiguous")
        if self.mode is LogicalViewOrderingMode.LEXICAL and self.ordinal_mapping:
            raise ValueError("LEXICAL ordering forbids an ordinal mapping")
        if (
            self.mode is LogicalViewOrderingMode.ORDINAL_MAPPING
            and not self.ordinal_mapping
        ):
            raise ValueError("ORDINAL_MAPPING ordering requires a mapping")


@dataclass(frozen=True)
class LogicalViewCardinalityContract:
    source_record_count: int | None
    record_count: int
    identity_field: str
    identity_count: int
    per_identity_count: int | None
    complete_coverage: bool
    forbid_nonmember_output: bool

    def __post_init__(self) -> None:
        if self.source_record_count is not None and (
            _require_exact_int(
                self.source_record_count,
                "source_record_count",
            )
            < 1
        ):
            raise ValueError("source_record_count must be positive or None")
        for field_name in ("record_count", "identity_count"):
            value = getattr(self, field_name)
            _require_exact_int(value, field_name)
            if value < 1:
                raise ValueError(f"{field_name} must be positive")
        if self.record_count < self.identity_count:
            raise ValueError("record_count must not be less than identity_count")
        if (
            self.source_record_count is not None
            and self.source_record_count < self.record_count
        ):
            raise ValueError("source_record_count must not be less than record_count")
        _require_nonempty(self.identity_field, "identity_field")
        if self.per_identity_count is not None and (
            _require_exact_int(
                self.per_identity_count,
                "per_identity_count",
            )
            < 1
        ):
            raise ValueError("per_identity_count must be positive or None")
        if (
            self.per_identity_count is not None
            and self.record_count
            != self.identity_count * self.per_identity_count
        ):
            raise ValueError(
                "record_count must equal identity_count times per_identity_count"
            )
        if not isinstance(self.complete_coverage, bool):
            raise TypeError("complete_coverage must be a boolean")
        if not isinstance(self.forbid_nonmember_output, bool):
            raise TypeError("forbid_nonmember_output must be a boolean")


@dataclass(frozen=True)
class LogicalViewDuplicatePolicy:
    duplicate_key: LogicalViewDuplicateAction
    normalized_output_row: LogicalViewDuplicateAction
    conflicting_row: LogicalViewDuplicateAction

    def __post_init__(self) -> None:
        for field_name in (
            "duplicate_key",
            "normalized_output_row",
            "conflicting_row",
        ):
            if not isinstance(getattr(self, field_name), LogicalViewDuplicateAction):
                raise TypeError(f"{field_name} must be a duplicate action")
        if self.duplicate_key is not LogicalViewDuplicateAction.REJECT:
            raise ValueError("duplicate logical keys must be rejected")
        if self.conflicting_row is not LogicalViewDuplicateAction.REJECT:
            raise ValueError("conflicting logical identities must be rejected")


@dataclass(frozen=True)
class LogicalViewIdentityContract:
    algorithm: str
    canonicalization: str
    encoding: str
    digest_representation: str
    include_view_id: bool
    include_view_contract_version: bool
    ordered_input_identities: bool
    output_payload: LogicalViewIdentityPayload
    payload_fields: tuple[str, ...]
    exclude_operational_paths: bool
    preimage_fields: tuple[str, ...]
    input_identity_fields: tuple[str, ...]
    input_identity_order: tuple[str, ...]
    input_kinds: tuple[LogicalViewInputKind, ...]
    content_identity_pattern: str
    forbidden_input_identity_fields: tuple[str, ...]
    output_payload_fields: tuple[str, ...]
    output_payload_kind: LogicalViewOutputPayloadKind
    output_identity_field: str | None
    complete_row_field_names: tuple[str, ...]
    row_representation: str | None
    typed_scalar_encodings: tuple[str, ...]
    scalar_encoding_contracts: tuple[LogicalViewScalarEncodingContract, ...]
    include_output_payload: bool

    def __post_init__(self) -> None:
        for field_name in (
            "algorithm",
            "canonicalization",
            "encoding",
            "digest_representation",
        ):
            _require_nonempty(getattr(self, field_name), field_name)
        for field_name in (
            "include_view_id",
            "include_view_contract_version",
            "ordered_input_identities",
            "exclude_operational_paths",
        ):
            if not isinstance(getattr(self, field_name), bool):
                raise TypeError(f"{field_name} must be a boolean")
        if not isinstance(self.output_payload, LogicalViewIdentityPayload):
            raise TypeError("output_payload must be a LogicalViewIdentityPayload")
        expected_preimage_fields = (
            "view_id",
            "view_contract_version",
            "input_identities",
            "output_payload",
        )
        expected_input_fields = ("input_id", "input_kind", "content_identity")
        expected_forbidden_fields = (
            "operational_path",
            "filename",
            "timestamp",
            "host",
            "filesystem_metadata",
        )
        expected_scalar_encodings = (
            "UTF8_STRING",
            "BOOLEAN",
            "INTEGER",
            "FINITE_BINARY64",
            "NULL",
            "IMMUTABLE_JSON",
        )
        if self.algorithm != "sha256":
            raise ValueError("algorithm must be sha256")
        if self.canonicalization != "RFC 8785":
            raise ValueError("canonicalization must be RFC 8785")
        if self.encoding != "UTF-8":
            raise ValueError("encoding must be UTF-8")
        if self.digest_representation != "sha256:<64-lowercase-hex>":
            raise ValueError("digest representation must be prefixed lowercase SHA-256")
        if not all(
            (
                self.include_view_id,
                self.include_view_contract_version,
                self.ordered_input_identities,
                self.include_output_payload,
                self.exclude_operational_paths,
            )
        ):
            raise ValueError("all required identity components must be included")
        if self.preimage_fields != expected_preimage_fields:
            raise ValueError("identity preimage fields are not canonical")
        if self.payload_fields != self.preimage_fields:
            raise ValueError("payload_fields must equal the canonical preimage fields")
        if self.input_identity_fields != expected_input_fields:
            raise ValueError("input identity fields are not canonical")
        _require_nonempty_tuple(self.input_identity_order, "input_identity_order")
        if len(set(self.input_identity_order)) != len(self.input_identity_order):
            raise ValueError("input identity order must not contain duplicates")
        if (
            not isinstance(self.input_kinds, tuple)
            or len(self.input_kinds) != len(self.input_identity_order)
            or any(not isinstance(kind, LogicalViewInputKind) for kind in self.input_kinds)
        ):
            raise ValueError("input kinds must align with ordered input identities")
        if self.content_identity_pattern != "sha256:<64-lowercase-hex>":
            raise ValueError("content identity pattern is not canonical")
        if self.forbidden_input_identity_fields != expected_forbidden_fields:
            raise ValueError("operational input identity fields must be excluded")
        if self.typed_scalar_encodings != expected_scalar_encodings:
            raise ValueError("typed scalar encodings are not canonical")
        if (
            not isinstance(self.scalar_encoding_contracts, tuple)
            or any(
                not isinstance(item, LogicalViewScalarEncodingContract)
                for item in self.scalar_encoding_contracts
            )
        ):
            raise TypeError("scalar_encoding_contracts must be immutable contracts")
        observed_scalar_kinds = tuple(
            item.scalar_kind.value for item in self.scalar_encoding_contracts
        )
        if observed_scalar_kinds != expected_scalar_encodings:
            raise ValueError("scalar encoding inventory must contain each kind once")
        if len(set(self.output_payload_fields)) != len(self.output_payload_fields):
            raise ValueError("output payload fields must be unique")
        if self.output_payload is LogicalViewIdentityPayload.ORDERED_CANDIDATE_IDENTITIES:
            if (
                self.output_payload_kind
                is not LogicalViewOutputPayloadKind.ORDERED_IDENTITY_ARRAY
                or self.output_payload_fields
                != ("payload_kind", "identity_field", "items")
                or self.output_identity_field != "candidate"
                or self.complete_row_field_names
                or self.row_representation is not None
            ):
                raise ValueError("ordered identity-array payload is not canonical")
        elif (
            self.output_payload_kind
            is not LogicalViewOutputPayloadKind.ORDERED_COMPLETE_ROWS
            or self.output_payload_fields != ("payload_kind", "field_names", "rows")
            or self.output_identity_field is not None
            or not self.complete_row_field_names
            or self.row_representation != "ORDERED_ARRAY"
        ):
            raise ValueError("ordered complete-row payload is not canonical")
        else:
            _require_nonempty_tuple(
                self.complete_row_field_names,
                "complete_row_field_names",
            )


@dataclass(frozen=True)
class LogicalViewContract:
    view_id: str
    canonical_name: str
    view_contract_version: int
    operation: LogicalViewOperation
    input_contract_ids: tuple[str, ...]
    filter_contract: LogicalViewFilterContract | None
    join_contract: LogicalViewJoinContract | None
    output_policy: LogicalViewOutputPolicy
    grain: tuple[str, ...]
    logical_key: tuple[str, ...]
    ordering: tuple[LogicalViewOrderingTerm, ...]
    cardinality: LogicalViewCardinalityContract
    duplicate_policy: LogicalViewDuplicatePolicy
    identity_contract: LogicalViewIdentityContract
    consumers: tuple[str, ...]
    persisted: bool = False
    scientific_authority: bool = False

    def __post_init__(self) -> None:
        _require_nonempty(self.view_id, "view_id")
        _require_nonempty(self.canonical_name, "canonical_name")
        if (
            not isinstance(self.view_contract_version, int)
            or self.view_contract_version < 1
        ):
            raise ValueError("view_contract_version must be positive")
        if not isinstance(self.operation, LogicalViewOperation):
            raise TypeError("operation must be a LogicalViewOperation")
        _require_nonempty_tuple(self.input_contract_ids, "input_contract_ids")
        if self.operation is LogicalViewOperation.FILTER:
            if self.filter_contract is None or self.join_contract is not None:
                raise ValueError("FILTER requires only a filter contract")
            if len(self.input_contract_ids) != 1:
                raise ValueError("FILTER requires exactly one input")
            if self.filter_contract.input_id != self.input_contract_ids[0]:
                raise ValueError("FILTER source must equal its declared input")
        else:
            if self.filter_contract is not None or self.join_contract is None:
                raise ValueError("INNER_JOIN requires only a join contract")
            if len(self.input_contract_ids) != 2:
                raise ValueError("INNER_JOIN requires exactly two ordered inputs")
            if self.input_contract_ids[0] == self.input_contract_ids[1]:
                raise ValueError("INNER_JOIN inputs must differ")
            if (
                self.join_contract.left_input_id != self.input_contract_ids[0]
                or self.join_contract.right_input_id != self.input_contract_ids[1]
            ):
                raise ValueError("INNER_JOIN bindings must match declared input order")
        if self.identity_contract.input_identity_order != self.input_contract_ids:
            raise ValueError("identity input order must match declared input order")
        if not isinstance(self.output_policy, LogicalViewOutputPolicy):
            raise TypeError("output_policy must be a LogicalViewOutputPolicy")
        _require_nonempty_tuple(self.grain, "grain")
        _require_nonempty_tuple(self.logical_key, "logical_key")
        if not isinstance(self.ordering, tuple) or not self.ordering:
            raise ValueError("ordering must be a non-empty tuple")
        if any(not isinstance(term, LogicalViewOrderingTerm) for term in self.ordering):
            raise TypeError("ordering must contain LogicalViewOrderingTerm values")
        if not isinstance(self.cardinality, LogicalViewCardinalityContract):
            raise TypeError("cardinality must be a logical-view cardinality")
        if not isinstance(self.duplicate_policy, LogicalViewDuplicatePolicy):
            raise TypeError("duplicate_policy must be a logical-view policy")
        if not isinstance(self.identity_contract, LogicalViewIdentityContract):
            raise TypeError("identity_contract must be a logical-view identity")
        _require_nonempty_tuple(self.consumers, "consumers")
        if self.persisted is not False:
            raise ValueError("A1 logical views must not be persisted")
        if self.scientific_authority is not False:
            raise ValueError(
                "A1 logical views must not create scientific authority"
            )


class RuntimeObservationRole(str, Enum):
    BASELINE = "BASELINE"
    INDEPENDENT_RERUN = "INDEPENDENT_RERUN"
    FUTURE_TEMPORAL_PACKAGE = "FUTURE_TEMPORAL_PACKAGE"


class RuntimeEntryOrdering(str, Enum):
    UTF8_RELATIVE_PATH = "UTF8_RELATIVE_PATH"
    DECLARED_INVENTORY = "DECLARED_INVENTORY"


class RuntimeInventorySource(str, Enum):
    AUTHORITY_QUALIFIED_INVOCATION = "AUTHORITY_QUALIFIED_INVOCATION"
    STATIC_DECLARED = "STATIC_DECLARED"


class RuntimeByteEvidencePolicy(str, Enum):
    RETAIN_EXACT_BYTES = "RETAIN_EXACT_BYTES"


class RuntimeMutationDetectionPolicy(str, Enum):
    PORTABLE_TWO_PASS_SNAPSHOT_V1 = "PORTABLE_TWO_PASS_SNAPSHOT_V1"


class RuntimeEvidenceAvailability(str, Enum):
    NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS = (
        "NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS"
    )


_RUNTIME_ENTRY_FIELDS = (
    "relative_path",
    "byte_count",
    "sha256",
    "content_bytes",
)
_RUNTIME_AUTHORITY_IDENTITY_FIELDS = (
    "execution_identity",
    "scientific_run_identity",
    "implementation_identity",
    "package_instance_identity",
    "generation_provenance_identity",
)
_RUNTIME_AUTHORITY_COLLECTION_FIELDS = ("frozen_input_identities",)
_RUNTIME_AUTHORITY_OPERATIONAL_FIELDS = ("operational_root_fingerprint",)
_RUNTIME_PAIR_EQUAL_FIELDS = (
    "scientific_run_identity",
    "implementation_identity",
    "frozen_input_identities",
    "package_contract_identity",
    "package_contract_version",
    "expected_inventory",
    "entry_ordering",
)
_RUNTIME_PAIR_DISTINCT_FIELDS = (
    "runtime_role",
    "execution_identity",
    "package_instance_identity",
    "generation_provenance_identity",
    "operational_root_fingerprint",
)
_RUNTIME_MUTATION_STEPS = (
    "root_metadata_before",
    "first_inventory",
    "file_metadata_before_read",
    "first_complete_bytes",
    "file_metadata_after_read",
    "second_inventory",
    "second_complete_bytes",
    "exact_cross_pass_equality",
)
_RUNTIME_FILE_METADATA_FIELDS = (
    "file_type",
    "device_identifier",
    "file_identifier",
    "size",
    "mtime_ns",
)
_RUNTIME_ROOT_METADATA_FIELDS = (
    "file_type",
    "device_identifier",
    "file_identifier",
    "mtime_ns",
)
_RUNTIME_REJECTED_FILESYSTEM_EVIDENCE = (
    "root_symlink",
    "artifact_symlink",
    "fifo",
    "socket",
    "block_device",
    "character_device",
    "unknown_file_type",
    "undeclared_file",
    "undeclared_directory",
)


def _require_exact_positive_int(value: object, field_name: str) -> None:
    if type(value) is not int or value < 1:
        raise ValueError(f"{field_name} must be an exact positive integer")


def _require_exact_string_tuple(
    value: object,
    field_name: str,
    *,
    allow_empty: bool = False,
) -> tuple[str, ...]:
    if type(value) is not tuple:
        raise TypeError(f"{field_name} must be an exact tuple")
    if not allow_empty and not value:
        raise ValueError(f"{field_name} must be nonempty")
    if any(type(item) is not str or not item for item in value):
        raise ValueError(f"{field_name} must contain nonempty exact strings")
    if len(set(value)) != len(value):
        raise ValueError(f"{field_name} must not contain duplicates")
    return value


@dataclass(frozen=True)
class RuntimePathContract:
    separator: str = "/"
    case_sensitive: bool = True
    unicode_normalization: str = "NONE"
    allow_absolute: bool = False
    allow_empty: bool = False
    allow_nul: bool = False
    allow_backslash: bool = False
    allow_leading_separator: bool = False
    allow_trailing_separator: bool = False
    allow_repeated_separator: bool = False
    allow_dot_component: bool = False
    allow_dotdot_component: bool = False
    allow_hidden_if_declared: bool = True
    allow_nested_if_declared: bool = True
    normalize_or_repair: bool = False

    def __post_init__(self) -> None:
        canonical = {
            "separator": "/",
            "case_sensitive": True,
            "unicode_normalization": "NONE",
            "allow_absolute": False,
            "allow_empty": False,
            "allow_nul": False,
            "allow_backslash": False,
            "allow_leading_separator": False,
            "allow_trailing_separator": False,
            "allow_repeated_separator": False,
            "allow_dot_component": False,
            "allow_dotdot_component": False,
            "allow_hidden_if_declared": True,
            "allow_nested_if_declared": True,
            "normalize_or_repair": False,
        }
        if any(getattr(self, name) != expected for name, expected in canonical.items()):
            raise ValueError("runtime path contract must use the frozen state")


@dataclass(frozen=True)
class RuntimeEntryContract:
    contract_version: int
    field_order: tuple[str, ...]
    relative_path_type: str
    byte_count_type: str
    sha256_type: str
    sha256_grammar: str
    content_bytes_type: str
    comparison_fields: tuple[str, ...]
    byte_policy: RuntimeByteEvidencePolicy
    path_contract: RuntimePathContract
    persisted: bool

    def __post_init__(self) -> None:
        _require_exact_positive_int(self.contract_version, "contract_version")
        _require_exact_string_tuple(self.field_order, "field_order")
        _require_exact_string_tuple(self.comparison_fields, "comparison_fields")
        if self.field_order != _RUNTIME_ENTRY_FIELDS:
            raise ValueError("runtime entry field order is not canonical")
        if self.comparison_fields != self.field_order:
            raise ValueError("comparison fields must equal runtime entry fields")
        labels = (
            (self.relative_path_type, "POSIX_RELATIVE_PATH"),
            (self.byte_count_type, "EXACT_NONNEGATIVE_INTEGER"),
            (self.sha256_type, "RAW_SHA256"),
            (self.sha256_grammar, "[0-9a-f]{64}"),
            (self.content_bytes_type, "IMMUTABLE_BYTES"),
        )
        if any(observed != expected for observed, expected in labels):
            raise ValueError("runtime entry scalar contract is not canonical")
        if self.byte_policy is not RuntimeByteEvidencePolicy.RETAIN_EXACT_BYTES:
            raise ValueError("runtime entries must retain exact bytes")
        if not isinstance(self.path_contract, RuntimePathContract):
            raise TypeError("path_contract must be a RuntimePathContract")
        if self.persisted is not False:
            raise ValueError("runtime entries must not be persisted")


@dataclass(frozen=True)
class RuntimeAuthorityRequirement:
    authority_contract_version: int
    authenticated: bool
    package_contract_identity_required: bool
    package_contract_version_required: bool
    inventory_authority_required: bool
    required_identity_fields: tuple[str, ...]
    required_collection_fields: tuple[str, ...]
    required_operational_fields: tuple[str, ...]

    def __post_init__(self) -> None:
        _require_exact_positive_int(
            self.authority_contract_version,
            "authority_contract_version",
        )
        required = (
            (self.required_identity_fields, _RUNTIME_AUTHORITY_IDENTITY_FIELDS),
            (self.required_collection_fields, _RUNTIME_AUTHORITY_COLLECTION_FIELDS),
            (self.required_operational_fields, _RUNTIME_AUTHORITY_OPERATIONAL_FIELDS),
        )
        for observed, expected in required:
            _require_exact_string_tuple(observed, "authority field inventory")
            if observed != expected:
                raise ValueError("runtime authority field inventory is not canonical")
        if any(
            value is not True
            for value in (
                self.authenticated,
                self.package_contract_identity_required,
                self.package_contract_version_required,
                self.inventory_authority_required,
            )
        ):
            raise ValueError("runtime authority requirements must be enabled")


@dataclass(frozen=True)
class RuntimeMutationEvidenceContract:
    required_steps: tuple[str, ...]
    file_metadata_fields: tuple[str, ...]
    root_metadata_fields: tuple[str, ...]

    def __post_init__(self) -> None:
        required = (
            (self.required_steps, _RUNTIME_MUTATION_STEPS),
            (self.file_metadata_fields, _RUNTIME_FILE_METADATA_FIELDS),
            (self.root_metadata_fields, _RUNTIME_ROOT_METADATA_FIELDS),
        )
        for observed, expected in required:
            _require_exact_string_tuple(observed, "mutation evidence inventory")
            if observed != expected:
                raise ValueError("mutation evidence inventory is not canonical")


@dataclass(frozen=True)
class RuntimeFilesystemEvidencePolicy:
    rejected_evidence: tuple[str, ...]
    directories_are_traversal_only: bool
    directories_are_package_entries: bool

    def __post_init__(self) -> None:
        _require_exact_string_tuple(self.rejected_evidence, "rejected_evidence")
        if self.rejected_evidence != _RUNTIME_REJECTED_FILESYSTEM_EVIDENCE:
            raise ValueError("filesystem rejection inventory is not canonical")
        if self.directories_are_traversal_only is not True:
            raise ValueError("directories must be traversal structure only")
        if self.directories_are_package_entries is not False:
            raise ValueError("directories must not be package entries")


@dataclass(frozen=True)
class RuntimePairCompatibilityContract:
    source_id: str
    counterpart_source_id: str
    required_equal_fields: tuple[str, ...]
    required_distinct_fields: tuple[str, ...]
    exact_comparison_fields: tuple[str, ...]
    require_symmetric_pair: bool

    def __post_init__(self) -> None:
        _require_nonempty(self.source_id, "source_id")
        _require_nonempty(self.counterpart_source_id, "counterpart_source_id")
        if self.source_id == self.counterpart_source_id:
            raise ValueError("runtime pair must not self-pair")
        inventories = (
            (self.required_equal_fields, _RUNTIME_PAIR_EQUAL_FIELDS),
            (self.required_distinct_fields, _RUNTIME_PAIR_DISTINCT_FIELDS),
            (self.exact_comparison_fields, _RUNTIME_ENTRY_FIELDS),
        )
        for observed, expected in inventories:
            _require_exact_string_tuple(observed, "runtime pair field inventory")
            if observed != expected:
                raise ValueError("runtime pair field inventory is not canonical")
        if set(self.required_equal_fields) & set(self.required_distinct_fields):
            raise ValueError("runtime pair equal and distinct fields overlap")
        if self.require_symmetric_pair is not True:
            raise ValueError("runtime pair must require symmetry")


def _validate_static_runtime_path(path: str, *, allow_nested: bool) -> None:
    if type(path) is not str or not path or "\x00" in path or "\\" in path:
        raise ValueError("declared runtime path is invalid")
    if path.startswith("/") or path.endswith("/") or "//" in path:
        raise ValueError("declared runtime path is not relative canonical POSIX")
    components = path.split("/")
    if any(component in {"", ".", ".."} for component in components):
        raise ValueError("declared runtime path contains a prohibited component")
    if not allow_nested and len(components) != 1:
        raise ValueError("nested declared runtime paths are prohibited")
    try:
        path.encode("utf-8", errors="strict")
    except UnicodeEncodeError as error:
        raise ValueError("declared runtime path is not valid UTF-8") from error


@dataclass(frozen=True)
class FutureManifestContractAuthority:
    contract_identity: str
    contract_version: int
    source_contract_id: str
    source_artifact_sha256: str
    schema_json_pointer: str
    manifest_json_pointer: str
    publication_json_pointer: str
    run_identity_json_pointer: str
    required_document_keys: tuple[str, ...]
    schema_version: int
    run_id_grammar: str
    run_id_authority_field: str
    ordered_artifacts: tuple[str, ...]
    artifact_value_keys: tuple[str, ...]
    manifest_path: str
    manifest_self_excluded: bool
    exact_document_keys: bool
    canonical_json_required: bool

    def __post_init__(self) -> None:
        if (
            type(self.contract_identity) is not str
            or len(self.contract_identity) != 71
            or not self.contract_identity.startswith("sha256:")
            or any(
                character not in "0123456789abcdef"
                for character in self.contract_identity[7:]
            )
        ):
            raise ValueError(
                "manifest contract identity must be prefixed lowercase SHA-256"
            )

        _require_exact_positive_int(
            self.contract_version,
            "manifest contract version",
        )

        if (
            type(self.source_contract_id) is not str
            or not self.source_contract_id
        ):
            raise ValueError(
                "manifest source contract must be an exact nonempty string"
            )

        if (
            type(self.source_artifact_sha256) is not str
            or len(self.source_artifact_sha256) != 64
            or any(
                character not in "0123456789abcdef"
                for character in self.source_artifact_sha256
            )
        ):
            raise ValueError(
                "manifest source artifact must be raw lowercase SHA-256"
            )

        pointer_fields = (
            (
                self.schema_json_pointer,
                "schema_json_pointer",
            ),
            (
                self.manifest_json_pointer,
                "manifest_json_pointer",
            ),
            (
                self.publication_json_pointer,
                "publication_json_pointer",
            ),
            (
                self.run_identity_json_pointer,
                "run_identity_json_pointer",
            ),
        )
        for pointer, field_name in pointer_fields:
            if (
                type(pointer) is not str
                or not pointer.startswith("/")
            ):
                raise ValueError(
                    f"{field_name} must be an absolute JSON Pointer"
                )

        _require_exact_string_tuple(
            self.required_document_keys,
            "manifest document keys",
        )
        _require_exact_positive_int(
            self.schema_version,
            "manifest schema version",
        )

        if (
            type(self.run_id_grammar) is not str
            or not self.run_id_grammar
        ):
            raise ValueError(
                "run_id_grammar must be an exact nonempty string"
            )
        if (
            type(self.run_id_authority_field) is not str
            or not self.run_id_authority_field
        ):
            raise ValueError(
                "run_id_authority_field must be an exact nonempty string"
            )

        _require_exact_string_tuple(
            self.ordered_artifacts,
            "manifest artifact order",
        )
        _require_exact_string_tuple(
            self.artifact_value_keys,
            "manifest artifact value keys",
        )

        for artifact_path in self.ordered_artifacts:
            _validate_static_runtime_path(
                artifact_path,
                allow_nested=False,
            )
        _validate_static_runtime_path(
            self.manifest_path,
            allow_nested=False,
        )

        for value, field_name in (
            (
                self.manifest_self_excluded,
                "manifest_self_excluded",
            ),
            (
                self.exact_document_keys,
                "exact_document_keys",
            ),
            (
                self.canonical_json_required,
                "canonical_json_required",
            ),
        ):
            if type(value) is not bool:
                raise TypeError(
                    f"{field_name} must be an exact boolean"
                )



@dataclass(frozen=True)
class FuturePackageContractAuthority:
    contract_identity: str
    contract_version: int
    source_contract_id: str
    source_artifact_sha256: str
    source_json_pointer: str
    role: RuntimeObservationRole
    declared_inventory: tuple[str, ...]
    ordering: RuntimeEntryOrdering
    expected_cardinality: int
    manifest_path: str
    prohibited_paths: tuple[str, ...]
    allow_nested_declared_paths: bool
    manifest_contract_authority: FutureManifestContractAuthority

    def __post_init__(self) -> None:
        if (
            type(self.contract_identity) is not str
            or len(self.contract_identity) != 71
            or not self.contract_identity.startswith("sha256:")
            or any(
                character not in "0123456789abcdef"
                for character in self.contract_identity[7:]
            )
        ):
            raise ValueError("contract_identity must be prefixed lowercase SHA-256")
        _require_exact_positive_int(self.contract_version, "contract_version")
        if type(self.source_contract_id) is not str or not self.source_contract_id:
            raise ValueError("source_contract_id must be an exact non-empty string")
        if (
            type(self.source_artifact_sha256) is not str
            or len(self.source_artifact_sha256) != 64
            or any(
                character not in "0123456789abcdef"
                for character in self.source_artifact_sha256
            )
        ):
            raise ValueError("source_artifact_sha256 must be raw lowercase SHA-256")
        if (
            type(self.source_json_pointer) is not str
            or not self.source_json_pointer.startswith("/")
        ):
            raise ValueError("source_json_pointer must be an absolute JSON Pointer")
        if type(self.role) is not RuntimeObservationRole:
            raise TypeError("role must be an exact RuntimeObservationRole")
        if type(self.ordering) is not RuntimeEntryOrdering:
            raise TypeError("ordering must be an exact RuntimeEntryOrdering")
        _require_exact_string_tuple(self.declared_inventory, "declared_inventory")
        _require_exact_positive_int(self.expected_cardinality, "expected_cardinality")
        if self.expected_cardinality != len(self.declared_inventory):
            raise ValueError("expected_cardinality must equal declared inventory")
        if type(self.manifest_path) is not str or not self.manifest_path:
            raise ValueError("manifest_path must be an exact non-empty string")
        _require_exact_string_tuple(self.prohibited_paths, "prohibited_paths")
        if type(self.allow_nested_declared_paths) is not bool:
            raise TypeError("allow_nested_declared_paths must be an exact boolean")
        if set(self.declared_inventory) & set(self.prohibited_paths):
            raise ValueError("declared and prohibited package paths overlap")
        for path in self.declared_inventory + self.prohibited_paths:
            _validate_static_runtime_path(
                path,
                allow_nested=self.allow_nested_declared_paths,
            )
        _validate_static_runtime_path(
            self.manifest_path,
            allow_nested=self.allow_nested_declared_paths,
        )

        if self.declared_inventory[-1] != self.manifest_path:
            raise ValueError("future package manifest must be the final inventory entry")

        manifest_authority = self.manifest_contract_authority
        if type(manifest_authority) is not FutureManifestContractAuthority:
            raise TypeError(
                "manifest_contract_authority must be an exact "
                "FutureManifestContractAuthority"
            )
        manifest_authority.__post_init__()


@dataclass(frozen=True)
class RuntimeObservationContract:
    runtime_contract_version: int
    role: RuntimeObservationRole
    entry_contract: RuntimeEntryContract
    ordering: RuntimeEntryOrdering
    inventory_source: RuntimeInventorySource
    declared_inventory: tuple[str, ...]
    expected_cardinality: int | None
    manifest_path: str | None
    prohibited_paths: tuple[str, ...]
    authority_requirement: RuntimeAuthorityRequirement
    mutation_policy: RuntimeMutationDetectionPolicy
    mutation_evidence_contract: RuntimeMutationEvidenceContract
    filesystem_evidence_policy: RuntimeFilesystemEvidencePolicy
    availability_when_missing: RuntimeEvidenceAvailability
    pair_contract: RuntimePairCompatibilityContract | None
    allow_nested_declared_paths: bool
    future_package_contract_authority: FuturePackageContractAuthority | None

    def __post_init__(self) -> None:
        _require_exact_positive_int(
            self.runtime_contract_version,
            "runtime_contract_version",
        )
        nested_types = (
            (self.role, RuntimeObservationRole, "role"),
            (self.entry_contract, RuntimeEntryContract, "entry_contract"),
            (self.ordering, RuntimeEntryOrdering, "ordering"),
            (self.inventory_source, RuntimeInventorySource, "inventory_source"),
            (
                self.authority_requirement,
                RuntimeAuthorityRequirement,
                "authority_requirement",
            ),
            (
                self.mutation_policy,
                RuntimeMutationDetectionPolicy,
                "mutation_policy",
            ),
            (
                self.mutation_evidence_contract,
                RuntimeMutationEvidenceContract,
                "mutation_evidence_contract",
            ),
            (
                self.filesystem_evidence_policy,
                RuntimeFilesystemEvidencePolicy,
                "filesystem_evidence_policy",
            ),
            (
                self.availability_when_missing,
                RuntimeEvidenceAvailability,
                "availability_when_missing",
            ),
        )
        for value, expected_type, field_name in nested_types:
            if not isinstance(value, expected_type):
                raise TypeError(f"{field_name} has an invalid type")
        _require_exact_string_tuple(
            self.declared_inventory,
            "declared_inventory",
            allow_empty=True,
        )
        _require_exact_string_tuple(
            self.prohibited_paths,
            "prohibited_paths",
            allow_empty=True,
        )
        if set(self.declared_inventory) & set(self.prohibited_paths):
            raise ValueError("declared and prohibited runtime paths overlap")
        if (
            self.mutation_policy
            is not RuntimeMutationDetectionPolicy.PORTABLE_TWO_PASS_SNAPSHOT_V1
        ):
            raise ValueError("unsupported runtime mutation policy")
        if (
            self.availability_when_missing
            is not RuntimeEvidenceAvailability.NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS
        ):
            raise ValueError("runtime absence state is not canonical")
        if type(self.allow_nested_declared_paths) is not bool:
            raise TypeError("allow_nested_declared_paths must be a boolean")

        if self.inventory_source is RuntimeInventorySource.AUTHORITY_QUALIFIED_INVOCATION:
            if self.declared_inventory or self.expected_cardinality is not None:
                raise ValueError("invocation inventory must not be statically declared")
            if self.ordering is not RuntimeEntryOrdering.UTF8_RELATIVE_PATH:
                raise ValueError("invocation inventory must use UTF-8 path ordering")
            if self.pair_contract is None or self.manifest_path is not None:
                raise ValueError("invocation inventory requires only pair metadata")
            if self.allow_nested_declared_paths is not True:
                raise ValueError("invocation inventories permit declared nested paths")
            if self.future_package_contract_authority is not None:
                raise ValueError("invocation inventory must not bind future package authority")
        elif self.inventory_source is RuntimeInventorySource.STATIC_DECLARED:
            _require_exact_positive_int(self.expected_cardinality, "expected_cardinality")
            if not self.declared_inventory:
                raise ValueError("static runtime inventory must be nonempty")
            if self.expected_cardinality != len(self.declared_inventory):
                raise ValueError("static runtime cardinality must equal inventory")
            if self.ordering is not RuntimeEntryOrdering.DECLARED_INVENTORY:
                raise ValueError("static runtime inventory must preserve declared order")
            if self.pair_contract is not None:
                raise ValueError("static runtime inventory must not have pair metadata")
            if self.allow_nested_declared_paths is not False:
                raise ValueError("static runtime inventory prohibits nested paths")
            if type(self.future_package_contract_authority) is not FuturePackageContractAuthority:
                raise TypeError("static runtime inventory requires future package authority")
        else:
            raise ValueError("unsupported runtime inventory source")

        for path in self.declared_inventory + self.prohibited_paths:
            _validate_static_runtime_path(
                path,
                allow_nested=self.allow_nested_declared_paths,
            )
        if self.manifest_path is not None:
            _validate_static_runtime_path(
                self.manifest_path,
                allow_nested=self.allow_nested_declared_paths,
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
    physical_schema: PhysicalSchemaContract | None = None
    runtime_observation_contract: RuntimeObservationContract | None = None

    def __post_init__(self) -> None:
        _require_nonempty(self.contract_id, "contract_id")
        _require_nonempty(self.canonical_name, "canonical_name")
        if not isinstance(self.category, SourceCategory):
            raise TypeError("category must be a SourceCategory")
        if not isinstance(self.authority, AuthorityBinding):
            raise TypeError("authority must be an AuthorityBinding")
        if self.physical_schema is not None and not isinstance(
            self.physical_schema,
            PhysicalSchemaContract,
        ):
            raise TypeError(
                "physical_schema must be a PhysicalSchemaContract or None"
            )
        if self.runtime_observation_contract is not None and not isinstance(
            self.runtime_observation_contract,
            RuntimeObservationContract,
        ):
            raise TypeError(
                "runtime_observation_contract must be a "
                "RuntimeObservationContract or None"
            )
        for field_name in (
            "persisted",
            "in_scientific_identity",
            "in_run_identity",
            "in_child_package_identity",
        ):
            if not isinstance(getattr(self, field_name), bool):
                raise TypeError(f"{field_name} must be a boolean")
        is_runtime = self.category is SourceCategory.RUNTIME_OBSERVATION
        has_runtime_contract = self.runtime_observation_contract is not None
        if is_runtime != has_runtime_contract:
            raise ValueError(
                "runtime category and runtime observation contract must coexist"
            )
        if has_runtime_contract:
            if self.physical_schema is not None:
                raise ValueError("runtime source must not have a physical schema")
            if self.persisted:
                raise ValueError("runtime source must not be persisted")
            if (
                self.in_scientific_identity
                or self.in_run_identity
                or self.in_child_package_identity
            ):
                raise ValueError("runtime source must not participate in identity")


@dataclass(frozen=True)
class ManifestRole:
    filename: str
    package_scope: str
    interchangeable: bool = False

    def __post_init__(self) -> None:
        _require_nonempty(self.filename, "filename")
        _require_nonempty(self.package_scope, "package_scope")
        if self.package_scope not in {
            "current_preregistration_package",
            "future_temporal_result_package",
        }:
            raise ValueError("package_scope is not supported")
        if self.interchangeable is not False:
            raise ValueError("A1 manifest roles are not interchangeable")
