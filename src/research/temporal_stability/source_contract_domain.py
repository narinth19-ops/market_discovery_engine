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
        if not isinstance(self.ordinal, int) or self.ordinal < 1:
            raise ValueError("ordinal must be a positive integer")
        _require_nonempty(self.name, "name")
        _require_nonempty(self.physical_type, "physical_type")
        _require_nonempty(self.scalar_domain, "scalar_domain")
        _require_nonempty(self.lexical_grammar, "lexical_grammar")
        if not isinstance(self.nullable, bool):
            raise TypeError("nullable must be a boolean")
        _require_nonempty(self.finite_policy, "finite_policy")
        _require_nonempty_tuple(self.enum_values, "enum_values")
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
            not isinstance(self.expected_cardinality, int)
            or self.expected_cardinality < 0
        ):
            raise ValueError(
                "expected_cardinality must be a non-negative integer or None"
            )
        _require_nonempty(self.duplicate_policy, "duplicate_policy")
        _require_nonempty(self.missing_policy, "missing_policy")
        _require_nonempty(self.extra_policy, "extra_policy")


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
