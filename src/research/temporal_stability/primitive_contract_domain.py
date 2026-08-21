"""Immutable metadata domain for the closed A7 primitive contracts."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re


__all__ = (
    "A7FailureCode", "AuthorityReference", "AuthoritySelectorKind",
    "ConfigurationValueKind", "CrossParameterConstraint",
    "DeterminismClass", "EvidenceRequirement", "ExecutionTypeReference",
    "ExecutionValueKind", "GenericBinding", "GenericMetadata",
    "GenericMetadataKind", "GenericMetadataRelation",
    "HistoricalParameterDisposition", "NormativeAuthorityReference",
    "OrderingSemantics", "OutputSchemaRule", "ParameterBindingRule", "PrimitiveContract",
    "PrimitiveContractValidationError", "PrimitiveId", "PrimitiveInputContract",
    "PrimitiveOutputContract", "PrimitiveParameterContract",
    "ResourcePolicyBinding", "SemanticFamily", "TypeConstructor",
)


class PrimitiveContractValidationError(ValueError):
    pass


class PrimitiveId(str, Enum):
    BOOLEAN_ALL = "BOOLEAN_ALL"
    BOOLEAN_FALSE_TO_INTEGER = "BOOLEAN_FALSE_TO_INTEGER"
    BUILD_PACKAGE_TREE = "BUILD_PACKAGE_TREE"
    CLASSIFY_DUPLICATE_GROUPS = "CLASSIFY_DUPLICATE_GROUPS"
    COMPARE_MANIFEST_TREE = "COMPARE_MANIFEST_TREE"
    COMPARE_PACKAGE_TREES = "COMPARE_PACKAGE_TREES"
    COMPARE_SCALAR = "COMPARE_SCALAR"
    COMPARE_SEQUENCE = "COMPARE_SEQUENCE"
    COUNT_ROWS = "COUNT_ROWS"
    COUNT_UNIQUE = "COUNT_UNIQUE"
    EXPAND_EXPECTED_CROSS_PRODUCT = "EXPAND_EXPECTED_CROSS_PRODUCT"
    FILTER_DUPLICATE_CLASS = "FILTER_DUPLICATE_CLASS"
    FILTER_TABLE = "FILTER_TABLE"
    GROUP_DISTINCT_COUNT = "GROUP_DISTINCT_COUNT"
    GROUP_TABLE = "GROUP_TABLE"
    INNER_JOIN = "INNER_JOIN"
    INTEGER_ADD = "INTEGER_ADD"
    JSON_POINTER_GET = "JSON_POINTER_GET"
    LOAD_COMPARATIVE_SNAPSHOT = "LOAD_COMPARATIVE_SNAPSHOT"
    LOAD_CSV_TYPED = "LOAD_CSV_TYPED"
    LOAD_EXTERNAL_ATTESTATION = "LOAD_EXTERNAL_ATTESTATION"
    LOAD_JSON_TYPED = "LOAD_JSON_TYPED"
    LOAD_VALIDATED_FUTURE_PACKAGE_JSON_MEMBER = (
        "LOAD_VALIDATED_FUTURE_PACKAGE_JSON_MEMBER"
    )
    LOAD_RAW_BYTES = "LOAD_RAW_BYTES"
    RENDER_MARKDOWN_TEMPLATE = "RENDER_MARKDOWN_TEMPLATE"
    SET_DIFFERENCE = "SET_DIFFERENCE"
    SHA256_BYTES = "SHA256_BYTES"
    SUM_INTEGER = "SUM_INTEGER"
    TABLE_TO_SET = "TABLE_TO_SET"
    VALIDATE_ENUM = "VALIDATE_ENUM"
    VALIDATE_FAMILY_MAPPING = "VALIDATE_FAMILY_MAPPING"
    VALIDATE_PARENT_EDGE_IDENTITY = "VALIDATE_PARENT_EDGE_IDENTITY"
    LOAD_VALIDATED_MANIFEST_TREE = "LOAD_VALIDATED_MANIFEST_TREE"


class ExecutionValueKind(str, Enum):
    BOOLEAN = "BOOLEAN"
    INTEGER = "INTEGER"
    BINARY64 = "BINARY64"
    UTF8_STRING = "UTF8_STRING"
    ENUM_VALUE = "ENUM_VALUE"
    RAW_BYTES = "RAW_BYTES"
    SHA256_HEX = "SHA256_HEX"
    JSON_NULL = "JSON_NULL"
    JSON_BOOLEAN = "JSON_BOOLEAN"
    JSON_INTEGER = "JSON_INTEGER"
    JSON_BINARY64 = "JSON_BINARY64"
    JSON_STRING = "JSON_STRING"
    JSON_ARRAY = "JSON_ARRAY"
    JSON_OBJECT = "JSON_OBJECT"
    ORDERED_SEQUENCE = "ORDERED_SEQUENCE"
    MATHEMATICAL_SET = "MATHEMATICAL_SET"
    TABLE_SCHEMA = "TABLE_SCHEMA"
    ROW = "ROW"
    TABLE = "TABLE"
    GROUPED_TABLE = "GROUPED_TABLE"
    PACKAGE_TREE = "PACKAGE_TREE"
    VALIDATED_MANIFEST_TREE = "VALIDATED_MANIFEST_TREE"
    VALIDATED_PHYSICAL_DATASET = "VALIDATED_PHYSICAL_DATASET"
    VALIDATED_LOGICAL_VIEW = "VALIDATED_LOGICAL_VIEW"
    VALIDATED_RUNTIME_OBSERVATION_PAIR = "VALIDATED_RUNTIME_OBSERVATION_PAIR"
    VALIDATED_FUTURE_PACKAGE_OBSERVATION = "VALIDATED_FUTURE_PACKAGE_OBSERVATION"
    VALIDATED_EXTERNAL_ATTESTATION = "VALIDATED_EXTERNAL_ATTESTATION"
    AUTHORITY_QUALIFIED_BYTE_EVIDENCE = "AUTHORITY_QUALIFIED_BYTE_EVIDENCE"
    PATH_SET = "PATH_SET"
    PRODUCT_SCHEMA = "ProductSchema"
    ORDERED_ENUM_LITERAL_SEQUENCE = "ORDERED_SEQUENCE<ENUM_VALUE>"
    ORDERED_UTF8_STRING_SEQUENCE = "ORDERED_SEQUENCE<UTF8_STRING>"
    PATH_SET_OR_ENUM_VALUE = "CLOSED_UNION<PATH_SET,ENUM_VALUE>"


class ConfigurationValueKind(str, Enum):
    FIELD_REFERENCE = "FIELD_REFERENCE"
    FIELD_REFERENCE_SEQUENCE = "FIELD_REFERENCE_SEQUENCE"
    TYPED_LITERAL = "TYPED_LITERAL"
    ENUM_LITERAL = "ENUM_LITERAL"
    JSON_POINTER = "JSON_POINTER"
    PREDICATE_AST = "PREDICATE_AST"
    SOURCE_BINDING = "SOURCE_BINDING"
    SCHEMA_BINDING = "SCHEMA_BINDING"
    IDENTITY_BINDING = "IDENTITY_BINDING"
    NULL_POLICY = "NULL_POLICY"
    CARDINALITY_POLICY = "CARDINALITY_POLICY"
    COLLISION_POLICY = "COLLISION_POLICY"
    PATH_SET = "PATH_SET"
    MEMBER_ROLE = "MEMBER_ROLE"
    TEMPLATE_ID = "TEMPLATE_ID"
    MAPPING_BINDING = "MAPPING_BINDING"
    AUTHORITY_REFERENCE = "AUTHORITY_REFERENCE"


class TypeConstructor(str, Enum):
    EXACT = "EXACT"
    GENERIC = "GENERIC"
    ORDERED_SEQUENCE = "ORDERED_SEQUENCE"
    MATHEMATICAL_SET = "MATHEMATICAL_SET"
    ROW = "ROW"
    TABLE = "TABLE"
    GROUPED_TABLE = "GROUPED_TABLE"
    CLOSED_UNION = "CLOSED_UNION"
    PARAMETER_BOUND_OUTPUT = "PARAMETER_BOUND_OUTPUT"
    SCALAR = "SCALAR"
    DUPLICATE_CLASSIFICATION = "DuplicateClassification"
    GROUP_DISTINCT_COUNT = "GroupDistinctCount"


class AuthoritySelectorKind(str, Enum):
    WHOLE_AUTHORITY = "WHOLE_AUTHORITY"
    WHOLE_ARTIFACT = "WHOLE_ARTIFACT"
    JSON_POINTER = "JSON_POINTER"
    SOURCE_CONTRACT_ID = "SOURCE_CONTRACT_ID"
    SOURCE_CONTRACT_SET = "SOURCE_CONTRACT_SET"
    EMBEDDED_BRIDGE = "EMBEDDED_BRIDGE"
    ARTIFACT_SECTION = "ARTIFACT_SECTION"


class ParameterBindingRule(str, Enum):
    NONNEGATIVE = "NONNEGATIVE"
    EXACT_BOOLEAN = "EXACT_BOOLEAN"
    EXACT_FIELD_RESOLUTION = "EXACT_FIELD_RESOLUTION"
    EXACT_ORDERED_UNIQUE_FIELD_NAMES = "EXACT_ORDERED_UNIQUE_FIELD_NAMES"
    EXACT_ENUM_LITERAL = "EXACT_ENUM_LITERAL"
    EXACT_ORDERED_UNIQUE_ENUM_LITERALS = "EXACT_ORDERED_UNIQUE_ENUM_LITERALS"
    SAFE_RELATIVE_PATH_SET = "SAFE_RELATIVE_PATH_SET"
    SAFE_RELATIVE_PATH_SET_OR_ALL_TRACKED_NON_MANIFEST = "SAFE_RELATIVE_PATH_SET_OR_ALL_TRACKED_NON_MANIFEST"
    EXACT_KIND_IDENTITY_VERSION = "EXACT_KIND_IDENTITY_VERSION"
    SEMANTIC_CORE_AST = "SEMANTIC_CORE_AST"
    RFC_6901 = "RFC_6901"


class CrossParameterConstraint(str, Enum):
    INPUT_ARITY_GTE_MINIMUM_INPUTS = "INPUT_ARITY_GTE_MINIMUM_INPUTS"
    INPUT_ARITY_EQUALS_FIELD_NAMES_LENGTH = "INPUT_ARITY_EQUALS_FIELD_NAMES_LENGTH"
    LEFT_KEYS_LENGTH_EQUALS_RIGHT_KEYS_LENGTH = "LEFT_KEYS_LENGTH_EQUALS_RIGHT_KEYS_LENGTH"
    INCLUDED_PATHS_AND_EXCLUDED_PATHS_USE_EXCLUSION_PRECEDENCE = "INCLUDED_PATHS_AND_EXCLUDED_PATHS_USE_EXCLUSION_PRECEDENCE"
    EXPECTED_TYPE_BINDS_OUTPUT_KIND = "EXPECTED_TYPE_BINDS_OUTPUT_KIND"
    TEMPLATE_ID_BINDS_EXACT_SLOT_INVENTORY = "TEMPLATE_ID_BINDS_EXACT_SLOT_INVENTORY"


class GenericMetadataKind(str, Enum):
    TYPE_VARIABLE_BINDING = "TYPE_VARIABLE_BINDING"
    ALTERNATIVE_TYPE_BINDING = "ALTERNATIVE_TYPE_BINDING"
    VARIADIC_DOMAIN_BINDING = "VARIADIC_DOMAIN_BINDING"
    PARAMETER_BOUND_TYPE = "PARAMETER_BOUND_TYPE"
    SCHEMA_BINDING = "SCHEMA_BINDING"
    CROSS_TYPE_CONSTRAINT = "CROSS_TYPE_CONSTRAINT"
    FIELD_TYPE_CONSTRAINT = "FIELD_TYPE_CONSTRAINT"
    ARITY_CONSTRAINT = "ARITY_CONSTRAINT"
    STRONGER_STATE_PAYLOAD_BINDING = "STRONGER_STATE_PAYLOAD_BINDING"


class GenericMetadataRelation(str, Enum):
    BOUND_FROM_INPUT_SCHEMA = "BOUND_FROM_INPUT_SCHEMA"
    BOUND_FROM_INPUT_GROUP_KEYS = "BOUND_FROM_INPUT_GROUP_KEYS"
    BOUND_FROM_INPUT_KEYS = "BOUND_FROM_INPUT_KEYS"
    BOUND_FROM_RESOLVED_KEYS = "BOUND_FROM_RESOLVED_KEYS"
    BOUND_FROM_LEFT_SCHEMA = "BOUND_FROM_LEFT_SCHEMA"
    BOUND_FROM_RIGHT_SCHEMA = "BOUND_FROM_RIGHT_SCHEMA"
    BOUND_FROM_A1_SCHEMA = "BOUND_FROM_A1_SCHEMA"
    BOUND_FROM_A1_JSON_SCHEMA = "BOUND_FROM_A1_JSON_SCHEMA"
    BOUND_FROM_OUTPUT_SHAPE_RULE = "BOUND_FROM_OUTPUT_SHAPE_RULE"
    BOUND_FROM_PROJECTED_SCHEMA = "BOUND_FROM_PROJECTED_SCHEMA"
    EXACT_SAME_SCALAR_KIND = "EXACT_SAME_SCALAR_KIND"
    EXACT_SAME_ELEMENT_KIND = "EXACT_SAME_ELEMENT_KIND"
    EXACT_SAME_MEMBER_KIND = "EXACT_SAME_MEMBER_KIND"
    EXACT_COMPATIBLE_KEY_PAIRS = "EXACT_COMPATIBLE_KEY_PAIRS"
    EXACTLY_ONE_INPUT_ALTERNATIVE = "EXACTLY_ONE_INPUT_ALTERNATIVE"
    EACH_VARIADIC_DOMAIN_BINDS_EXACTLY = "EACH_VARIADIC_DOMAIN_BINDS_EXACTLY"
    INPUT_ARITY_EQUALS_FIELD_NAMES_LENGTH = "INPUT_ARITY_EQUALS_FIELD_NAMES_LENGTH"
    OUTPUT_KIND_EQUALS_EXPECTED_TYPE = "OUTPUT_KIND_EQUALS_EXPECTED_TYPE"
    ROOT_PAYLOAD_IS_VALIDATED_IMMUTABLE = "ROOT_PAYLOAD_IS_VALIDATED_IMMUTABLE"
    BOUND_FROM_S18_SPECIALIZATION = "BOUND_FROM_S18_SPECIALIZATION"
    BOUND_FROM_TEMPLATE_SLOT_INVENTORY = "BOUND_FROM_TEMPLATE_SLOT_INVENTORY"
    FIELD_IS_NON_NULL_INTEGER = "FIELD_IS_NON_NULL_INTEGER"


class A7FailureCode(str, Enum):
    CONTRACT_UNAVAILABLE = "CONTRACT_UNAVAILABLE"
    PARAMETER_SCHEMA_FAILURE = "PARAMETER_SCHEMA_FAILURE"
    INPUT_TYPE_FAILURE = "INPUT_TYPE_FAILURE"
    CARDINALITY_FAILURE = "CARDINALITY_FAILURE"
    VALUE_FAILURE = "VALUE_FAILURE"
    CONFLICT_FAILURE = "CONFLICT_FAILURE"
    UNSUPPORTED_EVIDENCE = "UNSUPPORTED_EVIDENCE"
    NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS = "NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS"
    RESOURCE_LIMIT_FAILURE = "RESOURCE_LIMIT_FAILURE"


class DeterminismClass(str, Enum):
    PURE_DETERMINISTIC = "PURE_DETERMINISTIC"
    DETERMINISTIC_WITH_AUTHORITY_QUALIFIED_EVIDENCE = "DETERMINISTIC_WITH_AUTHORITY_QUALIFIED_EVIDENCE"
    NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS = "NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS"


class EvidenceRequirement(str, Enum):
    NONE = "NONE"
    AUTHORITY_QUALIFIED_INPUT = "AUTHORITY_QUALIFIED_INPUT"
    FUTURE_OR_EXTERNAL_EVIDENCE = "FUTURE_OR_EXTERNAL_EVIDENCE"


class SemanticFamily(str, Enum):
    AGGREGATE = "AGGREGATE"
    BOOLEAN = "BOOLEAN"
    COMPARISON = "COMPARISON"
    DUPLICATE = "DUPLICATE"
    FILTER = "FILTER"
    GROUP = "GROUP"
    HASH = "HASH"
    INTEGER = "INTEGER"
    JOIN = "JOIN"
    JSON = "JSON"
    LOAD = "LOAD"
    PACKAGE = "PACKAGE"
    RENDER = "RENDER"
    SET = "SET"
    VALIDATOR = "VALIDATOR"


class OutputSchemaRule(str, Enum):
    A1_JSON_SCHEMA = "A1_JSON_SCHEMA"
    A1_S21_MANIFEST_CONTRACT_AUTHORITY = "A1_S21_MANIFEST_CONTRACT_AUTHORITY"
    A1_SCHEMA = "A1_SCHEMA"
    CONFIGURED_FIELD_ORDER_AND_KINDS = "CONFIGURED_FIELD_ORDER_AND_KINDS"
    EXACT_CONTENT_BYTES = "EXACT_CONTENT_BYTES"
    EXACT_RENDERED_BYTES = "EXACT_RENDERED_BYTES"
    FIELD_NAMES_AND_BOUND_DOMAIN_KINDS = "FIELD_NAMES_AND_BOUND_DOMAIN_KINDS"
    IDENTITY_PRESERVING = "IDENTITY_PRESERVING"
    INPUT_SCHEMA_AND_KEYS = "INPUT_SCHEMA_AND_KEYS"
    LOWERCASE_64_HEX = "LOWERCASE_64_HEX"
    NONE = "NONE"
    NONNEGATIVE = "NONNEGATIVE"
    OUTPUT_SHAPE_AUTHORITY = "OUTPUT_SHAPE_AUTHORITY"
    PARAMETER_BOUND_EXACT_KIND = "PARAMETER_BOUND_EXACT_KIND"
    S21_ENTRY_PROJECTION = "S21_ENTRY_PROJECTION"
    SAME_MEMBER_KIND = "SAME_MEMBER_KIND"
    SELECTED_MEMBER_ENTRIES = "SELECTED_MEMBER_ENTRIES"
    UNCHANGED = "UNCHANGED"


class OrderingSemantics(str, Enum):
    A1_ATTESTATION_PAYLOAD_ORDER = "A1_ATTESTATION_PAYLOAD_ORDER"
    A1_S21_EXACT_MANIFEST_ARTIFACT_ORDER = "A1_S21_EXACT_MANIFEST_ARTIFACT_ORDER"
    A1_DATASET_ORDER = "A1_DATASET_ORDER"
    A1_PROPERTY_ORDER = "A1_PROPERTY_ORDER"
    CANONICAL_MEMBER_VALUE_ORDER = "CANONICAL_MEMBER_VALUE_ORDER"
    EXACT_BYTES = "EXACT_BYTES"
    FIRST_OCCURRENCE_GROUP_ORDER = "FIRST_OCCURRENCE_GROUP_ORDER"
    INPUT_ORDER_IRRELEVANT = "INPUT_ORDER_IRRELEVANT"
    LEFT_INPUT_ORDER_THEN_RIGHT_MATCH_ORDER = "LEFT_INPUT_ORDER_THEN_RIGHT_MATCH_ORDER"
    MODE_SPECIFIC_AUTHORITY_ORDER = "MODE_SPECIFIC_AUTHORITY_ORDER"
    NONE = "NONE"
    POSITIONAL = "POSITIONAL"
    PRESERVE_INPUT_ORDER = "PRESERVE_INPUT_ORDER"
    RFC_6901_TRAVERSAL = "RFC_6901_TRAVERSAL"
    S21_AUTHORITY_ORDER = "S21_AUTHORITY_ORDER"
    SELECTED_MEMBER_AUTHORITY_ORDER = "SELECTED_MEMBER_AUTHORITY_ORDER"
    TEMPLATE_BLOCK_AND_SLOT_AUTHORITY_ORDER = "TEMPLATE_BLOCK_AND_SLOT_AUTHORITY_ORDER"
    UNORDERED_VALUE = "UNORDERED_VALUE"
    UPSTREAM_LEFT_PATH_ORDER_THEN_RIGHT_ONLY = "UPSTREAM_LEFT_PATH_ORDER_THEN_RIGHT_ONLY"


class ResourcePolicyBinding(str, Enum):
    NONE = "NONE"
    EXPAND_EXPECTED_CROSS_PRODUCT = "EXPAND_EXPECTED_CROSS_PRODUCT"
    INNER_JOIN = "INNER_JOIN"
    GROUP_TABLE = "GROUP_TABLE"
    GROUP_DISTINCT_COUNT = "GROUP_DISTINCT_COUNT"
    LOAD_RAW_BYTES = "LOAD_RAW_BYTES"
    LOAD_VALIDATED_MANIFEST_TREE = "LOAD_VALIDATED_MANIFEST_TREE"
    BUILD_PACKAGE_TREE = "BUILD_PACKAGE_TREE"
    COMPARE_PACKAGE_TREES = "COMPARE_PACKAGE_TREES"
    COMPARE_MANIFEST_TREE = "COMPARE_MANIFEST_TREE"
    RENDER_MARKDOWN_TEMPLATE = "RENDER_MARKDOWN_TEMPLATE"


class HistoricalParameterDisposition(str, Enum):
    NONE = "NONE"
    BINDING_AUTHORITY = "BINDING_AUTHORITY"
    LEGACY_TOKEN_MAPPING = "LEGACY_TOKEN_MAPPING"
    EMBEDDED_MAPPING_REPLACED_BY_AUTHORITY = "EMBEDDED_MAPPING_REPLACED_BY_AUTHORITY"
    EMBEDDED_VALUES_REPLACED_BY_AUTHORITIES = "EMBEDDED_VALUES_REPLACED_BY_AUTHORITIES"
    MAPPING_PLACEHOLDER_REPLACED_BY_EXACT_JSON_SPECIALIZATIONS = "MAPPING_PLACEHOLDER_REPLACED_BY_EXACT_JSON_SPECIALIZATIONS"


def _exact_string(value: object, field: str) -> str:
    if type(value) is not str:
        raise TypeError(f"{field} must be an exact str")
    if not value:
        raise PrimitiveContractValidationError(f"{field} must be nonempty")
    return value


def _exact_bool(value: object, field: str) -> bool:
    if type(value) is not bool:
        raise TypeError(f"{field} must be an exact bool")
    return value


def _positive_int(value: object, field: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{field} must be an exact int")
    if value <= 0:
        raise PrimitiveContractValidationError(f"{field} must be positive")
    return value


def _optional_nonnegative(value: object, field: str) -> int | None:
    if value is None:
        return None
    if type(value) is not int:
        raise TypeError(f"{field} must be an exact int or None")
    if value < 0:
        raise PrimitiveContractValidationError(f"{field} must be nonnegative")
    return value


def _tuple(value: object, field: str) -> tuple[object, ...]:
    if type(value) is not tuple:
        raise TypeError(f"{field} must be an exact tuple")
    return value


def _unique(values: tuple[object, ...], field: str) -> None:
    if len(values) != len(set(values)):
        raise PrimitiveContractValidationError(f"{field} contains duplicates")


@dataclass(frozen=True)
class AuthorityReference:
    authority_kind: str
    authority_identity: str
    version_field: str
    version: int

    def __post_init__(self) -> None:
        _exact_string(self.authority_kind, "authority_kind")
        identity = _exact_string(self.authority_identity, "authority_identity")
        if re.fullmatch(r"sha256:[0-9a-f]{64}", identity) is None:
            raise PrimitiveContractValidationError("authority_identity is not canonical")
        _exact_string(self.version_field, "version_field")
        _positive_int(self.version, "version")


@dataclass(frozen=True)
class NormativeAuthorityReference:
    authority_kind: str
    authority_identity: str
    authority_version_field: str | None
    authority_version: int | None
    selector_kind: AuthoritySelectorKind
    selector_value: str | tuple[str, ...] | None

    def __post_init__(self) -> None:
        _exact_string(self.authority_kind, "authority_kind")
        if re.fullmatch(r"sha256:[0-9a-f]{64}", _exact_string(self.authority_identity, "authority_identity")) is None:
            raise PrimitiveContractValidationError("authority_identity is not canonical")
        if (self.authority_version_field is None) != (self.authority_version is None):
            raise PrimitiveContractValidationError("authority version pair must be jointly null")
        if self.authority_version_field is not None:
            _exact_string(self.authority_version_field, "authority_version_field")
            _positive_int(self.authority_version, "authority_version")
        if type(self.selector_kind) is not AuthoritySelectorKind:
            raise TypeError("selector_kind must be AuthoritySelectorKind")
        if self.selector_kind in (AuthoritySelectorKind.WHOLE_AUTHORITY, AuthoritySelectorKind.WHOLE_ARTIFACT):
            if self.selector_value is not None:
                raise PrimitiveContractValidationError("whole-authority selector must be null")
        elif self.selector_kind is AuthoritySelectorKind.JSON_POINTER:
            if (type(self.selector_value) is not str
                    or not self.selector_value.startswith("/")
                    or re.search(r"~(?![01])", self.selector_value) is not None):
                raise PrimitiveContractValidationError("invalid JSON pointer")
        elif self.selector_kind is AuthoritySelectorKind.SOURCE_CONTRACT_SET:
            values = _tuple(self.selector_value, "selector_value")
            if not values or any(type(value) is not str or not value for value in values):
                raise PrimitiveContractValidationError("invalid source contract set")
            _unique(values, "selector_value")
        else:
            _exact_string(self.selector_value, "selector_value")

    @property
    def symbol(self) -> str:
        key = (self.authority_kind, self.authority_identity,
               self.authority_version_field, self.authority_version,
               self.selector_kind.value,
               tuple(self.selector_value) if type(self.selector_value) is tuple else self.selector_value)
        try:
            return _AUTHORITY_SYMBOLS[key]
        except KeyError as error:
            raise PrimitiveContractValidationError("unknown normative authority reference") from error


_AUTHORITY_SYMBOLS = {
    ('MDE_A7_SEMANTIC_CORE', 'sha256:ecf88caedc0d07c9ddaea6b73a7104eab3dcdf8d49d22928c2f06df2f9b2595c', 'semantic_core_contract_version', 1, 'WHOLE_AUTHORITY', None): 'SEMANTIC_CORE',
    ('MDE_A7_LEDGER_PRIMITIVE_BINDINGS', 'sha256:79eb31eec3488622dddaf1558ea0fb8a186ba8cb9933dafa005ea374e5d7bcf0', 'binding_contract_version', 1, 'WHOLE_AUTHORITY', None): 'LEDGER_BINDING',
    ("MDE_A7_RESOURCE_POLICY", "sha256:db96d2b5445d8dbc9c1db948edd07b987b8fa8feb939fd9aa4e2d1002b247305", "resource_policy_version", 1, "WHOLE_AUTHORITY", None): "RESOURCE_POLICY",
    ("MDE_A1_S21_FUTURE_MANIFEST_CONTRACT_AUTHORITY", "sha256:7d6f3460f66fb2dc9f692abb57a67cf354b6733972496be54e0406b9802e5b91", "contract_version", 1, "WHOLE_AUTHORITY", None): "A1_S21_MANIFEST_CONTRACT_AUTHORITY",
    ("MDE_A7_OUTPUT_SHAPE_OWNER_DECISIONS", "sha256:bd401765dc579ca3332a8103fcbe610df1360953b94290ded72a3e779406d144", "owner_decision_version", 1, "WHOLE_AUTHORITY", None): "OUTPUT_SHAPE",
    ("MDE_EXECUTABLE_RECONCILIATION_LEDGER", "sha256:df117b5b4d970f9b25f48defdef242f6d05efc926c4345a49da7dea90e386718", None, None, "WHOLE_ARTIFACT", None): "LEDGER",
    ("MDE_GENERATION_2_TEMPORAL_STABILITY_A1_AUTHORITATIVE_SOURCE_CONTRACT", "sha256:83bedcfe702e0ba4c571e147400b2e6ab285d3cc77551421f3d725c0153893f2", "contract_version", 1, "WHOLE_AUTHORITY", None): "A1",
    ("MDE_GENERATION_2_TEMPORAL_STABILITY_A1_AUTHORITATIVE_SOURCE_CONTRACT", "sha256:83bedcfe702e0ba4c571e147400b2e6ab285d3cc77551421f3d725c0153893f2", "contract_version", 1, "SOURCE_CONTRACT_ID", "S15"): "A1_S15",
    ("MDE_GENERATION_2_TEMPORAL_STABILITY_A1_AUTHORITATIVE_SOURCE_CONTRACT", "sha256:83bedcfe702e0ba4c571e147400b2e6ab285d3cc77551421f3d725c0153893f2", "contract_version", 1, "SOURCE_CONTRACT_SET", ("S08","S09")): "A1_RUNTIME",
    ("MDE_GENERATION_2_TEMPORAL_STABILITY_A1_AUTHORITATIVE_SOURCE_CONTRACT", "sha256:83bedcfe702e0ba4c571e147400b2e6ab285d3cc77551421f3d725c0153893f2", "contract_version", 1, "SOURCE_CONTRACT_ID", "S18"): "MARKDOWN_TEMPLATES",
    ("MDE_GENERATION_2_TEMPORAL_STABILITY_PREREGISTRATION_R3", "sha256:283556191a0e960f7c1817c3805ea3facef3830fa4fe2cb5d99d1486245d2d10", "contract_version", 3, "JSON_POINTER", "/deterministic_markdown_contract"): "MARKDOWN_SLOT_BINDINGS",
    ("MDE_A7_OUTPUT_SHAPE_OWNER_DECISIONS", "sha256:bd401765dc579ca3332a8103fcbe610df1360953b94290ded72a3e779406d144", "owner_decision_version", 1, "EMBEDDED_BRIDGE", "family_mapping_bridge"): "FAMILY_MAPPING_AUTHORITY",
    ("MDE_A7_OUTPUT_SHAPE_OWNER_DECISIONS", "sha256:bd401765dc579ca3332a8103fcbe610df1360953b94290ded72a3e779406d144", "owner_decision_version", 1, "EMBEDDED_BRIDGE", "parent_edge_grammar_bridge"): "CANDIDATE_GRAMMAR",
    ("MDE_A7_OUTPUT_SHAPE_OWNER_DECISIONS", "sha256:bd401765dc579ca3332a8103fcbe610df1360953b94290ded72a3e779406d144", "owner_decision_version", 1, "ARTIFACT_SECTION", "family_mapping_bridge.mapping.family"): "FAMILY_ENUM",
    ("MDE_GENERATION_2_TEMPORAL_STABILITY_PREREGISTRATION_R3", "sha256:283556191a0e960f7c1817c3805ea3facef3830fa4fe2cb5d99d1486245d2d10", "contract_version", 3, "JSON_POINTER", "/normalized_record_equality_contract"): "NORMALIZED_RECORD_EQUALITY_CONTRACT",
}


_GENERIC_SUBJECTS = frozenset(("ATTESTATION_ROOT", "E", "FIELD", "INPUT_ARITY", "J", "K", "KEY_PAIRS", "L", "OUTPUT_KIND", "P", "R", "S", "SLOT_SCHEMA", "TEMPLATE_SCHEMA"))
_GENERIC_COMBINATIONS = (
    ("S=INPUT_SCHEMA", "TYPE_VARIABLE_BINDING", ("S",), "BOUND_FROM_INPUT_SCHEMA", "ordered_input_contracts[0]"),
    ("K=INPUT_GROUP_KEYS", "TYPE_VARIABLE_BINDING", ("K",), "BOUND_FROM_INPUT_GROUP_KEYS", "ordered_input_contracts[0]"),
    ("S=EXACT_SAME_SCALAR_KIND", "TYPE_VARIABLE_BINDING", ("S",), "EXACT_SAME_SCALAR_KIND", ("ordered_input_contracts[0]", "ordered_input_contracts[1]")),
    ("E=EXACT_SAME_ELEMENT_KIND", "TYPE_VARIABLE_BINDING", ("E",), "EXACT_SAME_ELEMENT_KIND", ("ordered_input_contracts[0]", "ordered_input_contracts[1]")),
    ("S_OR_E=INPUT_BOUND", "ALTERNATIVE_TYPE_BINDING", ("S", "E"), "EXACTLY_ONE_INPUT_ALTERNATIVE", ("TABLE<S>", "MATHEMATICAL_SET<E>")),
    ("EACH_DOMAIN_BINDS_EXACTLY", "VARIADIC_DOMAIN_BINDING", ("S", "E"), "EACH_VARIADIC_DOMAIN_BINDS_EXACTLY", "ordered_input_contracts[0]"),
    ("INPUT_ARITY=FIELD_NAMES_LENGTH", "ARITY_CONSTRAINT", ("INPUT_ARITY",), "INPUT_ARITY_EQUALS_FIELD_NAMES_LENGTH", "field_names"),
    ("K=INPUT_KEYS", "TYPE_VARIABLE_BINDING", ("K",), "BOUND_FROM_INPUT_KEYS", "ordered_input_contracts[0]"),
    ("K=RESOLVED_KEYS", "TYPE_VARIABLE_BINDING", ("K",), "BOUND_FROM_RESOLVED_KEYS", "keys"),
    ("L=LEFT_SCHEMA", "TYPE_VARIABLE_BINDING", ("L",), "BOUND_FROM_LEFT_SCHEMA", "ordered_input_contracts[0]"),
    ("R=RIGHT_SCHEMA", "TYPE_VARIABLE_BINDING", ("R",), "BOUND_FROM_RIGHT_SCHEMA", "ordered_input_contracts[1]"),
    ("KEY_PAIRS=EXACT_COMPATIBLE", "CROSS_TYPE_CONSTRAINT", ("KEY_PAIRS",), "EXACT_COMPATIBLE_KEY_PAIRS", ("left_keys", "right_keys")),
    ("J=OUTPUT_SHAPE_RULE", "TYPE_VARIABLE_BINDING", ("J",), "BOUND_FROM_OUTPUT_SHAPE_RULE", "output_contract"),
    ("OUTPUT_KIND=EXPECTED_TYPE", "PARAMETER_BOUND_TYPE", ("OUTPUT_KIND",), "OUTPUT_KIND_EQUALS_EXPECTED_TYPE", "expected_type"),
    ("ATTESTATION_ROOT=VALIDATED_IMMUTABLE_PAYLOAD", "STRONGER_STATE_PAYLOAD_BINDING", ("ATTESTATION_ROOT",), "ROOT_PAYLOAD_IS_VALIDATED_IMMUTABLE", "VALIDATED_EXTERNAL_ATTESTATION"),
    ("S=A1_RESOLVED_SCHEMA", "TYPE_VARIABLE_BINDING", ("S",), "BOUND_FROM_A1_SCHEMA", "VALIDATED_PHYSICAL_DATASET<CSV,S>"),
    ("S=A1_RESOLVED_JSON_SCHEMA", "TYPE_VARIABLE_BINDING", ("S",), "BOUND_FROM_A1_JSON_SCHEMA", "VALIDATED_PHYSICAL_DATASET<JSON,S>"),
    ("TEMPLATE_SCHEMA=S18_SPECIALIZATION", "SCHEMA_BINDING", ("TEMPLATE_SCHEMA",), "BOUND_FROM_S18_SPECIALIZATION", "MarkdownTemplateCatalogSchema"),
    ("SLOT_SCHEMA=TEMPLATE_ID_EXACT_INVENTORY", "SCHEMA_BINDING", ("SLOT_SCHEMA",), "BOUND_FROM_TEMPLATE_SLOT_INVENTORY", "RenderSlotPayloadSchema"),
    ("E=EXACT_SAME_MEMBER_KIND", "TYPE_VARIABLE_BINDING", ("E",), "EXACT_SAME_MEMBER_KIND", ("ordered_input_contracts[0]", "ordered_input_contracts[1]", "output_contract")),
    ("FIELD=NON_NULL_INTEGER", "FIELD_TYPE_CONSTRAINT", ("FIELD",), "FIELD_IS_NON_NULL_INTEGER", "field"),
    ("P=PROJECTED_SCHEMA", "TYPE_VARIABLE_BINDING", ("P",), "BOUND_FROM_PROJECTED_SCHEMA", "fields"),
    ("S=INPUT_SCHEMA_WITH_FAMILY_KEY_AND_ORDINAL", "TYPE_VARIABLE_BINDING", ("S",), "BOUND_FROM_INPUT_SCHEMA", "ordered_input_contracts[0]"),
)

@dataclass(frozen=True)
class GenericMetadata:
    raw_entry: str
    kind: GenericMetadataKind
    subjects: tuple[str, ...]
    relation: GenericMetadataRelation
    target: str | tuple[str, ...]

    def __post_init__(self) -> None:
        raw = _exact_string(self.raw_entry, "raw_entry")
        if type(self.kind) is not GenericMetadataKind:
            raise TypeError("kind must be GenericMetadataKind")
        subjects = _tuple(self.subjects, "subjects")
        if not subjects or any(type(value) is not str or value not in _GENERIC_SUBJECTS for value in subjects):
            raise PrimitiveContractValidationError("generic subjects are not closed")
        _unique(subjects, "subjects")
        if type(self.relation) is not GenericMetadataRelation:
            raise TypeError("relation must be GenericMetadataRelation")
        if type(self.target) is str:
            _exact_string(self.target, "target")
        elif type(self.target) is tuple:
            if not self.target or any(type(value) is not str or not value for value in self.target):
                raise PrimitiveContractValidationError("invalid generic target")
        else:
            raise TypeError("target must be exact str or tuple")
        if (raw, self.kind.value, subjects, self.relation.value, self.target) not in _GENERIC_COMBINATIONS:
            raise PrimitiveContractValidationError("generic metadata combination is not closed")


@dataclass(frozen=True)
class ExecutionTypeReference:
    constructor: TypeConstructor
    execution_kind: ExecutionValueKind | None
    arguments: tuple[ExecutionTypeReference, ...]
    generic_symbol: str | None
    specialization: str | None

    def __post_init__(self) -> None:
        if type(self.constructor) is not TypeConstructor:
            raise TypeError("constructor must be TypeConstructor")
        arguments = _tuple(self.arguments, "arguments")
        if any(type(value) is not ExecutionTypeReference for value in arguments):
            raise TypeError("arguments must contain ExecutionTypeReference")
        if self.execution_kind is not None and type(self.execution_kind) is not ExecutionValueKind:
            raise TypeError("execution_kind must be ExecutionValueKind or None")
        if self.generic_symbol is not None:
            _exact_string(self.generic_symbol, "generic_symbol")
        if self.specialization is not None:
            _exact_string(self.specialization, "specialization")
            if self.specialization not in _CLOSED_SPECIALIZATIONS:
                raise PrimitiveContractValidationError("unknown type specialization")
        if self.constructor is TypeConstructor.EXACT:
            if self.execution_kind is None or self.generic_symbol is not None:
                raise PrimitiveContractValidationError("invalid exact type reference")
        elif self.constructor is TypeConstructor.GENERIC:
            if self.execution_kind is not None or arguments or self.generic_symbol is None or self.specialization is not None:
                raise PrimitiveContractValidationError("invalid generic type reference")
        elif self.constructor is TypeConstructor.PARAMETER_BOUND_OUTPUT:
            if self.execution_kind is not None or arguments or self.generic_symbol != "expected_type" or self.specialization is not None:
                raise PrimitiveContractValidationError("invalid parameter-bound output")
        else:
            if self.constructor is TypeConstructor.CLOSED_UNION:
                bad_arity = len(arguments) < 2
            elif self.constructor is TypeConstructor.GROUPED_TABLE:
                bad_arity = len(arguments) != 2
            else:
                bad_arity = len(arguments) != 1
            if self.execution_kind is not None or self.generic_symbol is not None or self.specialization is not None or bad_arity:
                raise PrimitiveContractValidationError("invalid constructed type reference")
            if self.constructor is TypeConstructor.CLOSED_UNION:
                _unique(arguments, "closed union alternatives")

    @property
    def parameter_name(self) -> str | None:
        return self.generic_symbol if self.constructor is TypeConstructor.PARAMETER_BOUND_OUTPUT else None

    @property
    def parameter_mapping(self) -> tuple[tuple[str, ExecutionValueKind], ...]:
        if self.constructor is not TypeConstructor.PARAMETER_BOUND_OUTPUT:
            return ()
        return (("INTEGER", ExecutionValueKind.INTEGER), ("SHA256_HEX", ExecutionValueKind.SHA256_HEX))

    @property
    def canonical_expression(self) -> str:
        if self.constructor is TypeConstructor.GENERIC:
            return self.generic_symbol
        if self.constructor is TypeConstructor.PARAMETER_BOUND_OUTPUT:
            return "EXPECTED_TYPE"
        head = self.execution_kind.value if self.constructor is TypeConstructor.EXACT else self.constructor.value
        parts = ([self.specialization] if self.specialization is not None else []) + [item.canonical_expression for item in self.arguments]
        return head if not parts else f"{head}<{','.join(parts)}>"


_CLOSED_SPECIALIZATIONS = {
    "CSV", "JSON", "MarkdownTemplateCatalogSchema", "RenderSlotPayloadSchema",
    "DuplicateClassificationSchema", "S10_COMPATIBLE_SCHEMA",
    "ManifestMismatchSchema", "PackageMismatchSchema", "ProductSchema",
    "INPUT_PLUS_IS_VALID_BOOLEAN", "S_PLUS_IS_VALID_BOOLEAN",
}


@dataclass(frozen=True)
class PrimitiveInputContract:
    ordinal: int
    accepted_types: tuple[ExecutionTypeReference, ...]
    variadic: bool
    minimum_arity: int
    maximum_arity: int | None

    def __post_init__(self) -> None:
        _positive_int(self.ordinal, "ordinal")
        values = _tuple(self.accepted_types, "accepted_types")
        if not values or any(type(value) is not ExecutionTypeReference for value in values):
            raise PrimitiveContractValidationError("accepted_types must be nonempty and closed")
        _unique(values, "accepted_types")
        _exact_bool(self.variadic, "variadic")
        minimum = _optional_nonnegative(self.minimum_arity, "minimum_arity")
        maximum = _optional_nonnegative(self.maximum_arity, "maximum_arity")
        if minimum is None or (maximum is not None and maximum < minimum):
            raise PrimitiveContractValidationError("invalid arity")
        if not self.variadic and (minimum != 1 or maximum != 1):
            raise PrimitiveContractValidationError("nonvariadic input must have arity one")


@dataclass(frozen=True)
class PrimitiveOutputContract:
    output_type: ExecutionTypeReference
    schema_rule: OutputSchemaRule

    def __post_init__(self) -> None:
        if type(self.output_type) is not ExecutionTypeReference:
            raise TypeError("output_type must be ExecutionTypeReference")
        if type(self.schema_rule) is not OutputSchemaRule:
            raise TypeError("schema_rule must be OutputSchemaRule")


@dataclass(frozen=True)
class GenericBinding:
    symbol: str
    binding_source: str
    invariant: bool
    allowed_constructors: tuple[TypeConstructor, ...]

    def __post_init__(self) -> None:
        _exact_string(self.symbol, "symbol")
        _exact_string(self.binding_source, "binding_source")
        if _exact_bool(self.invariant, "invariant") is not True:
            raise PrimitiveContractValidationError("generic binding must be invariant")
        values = _tuple(self.allowed_constructors, "allowed_constructors")
        if not values or any(type(value) is not TypeConstructor for value in values):
            raise PrimitiveContractValidationError("allowed_constructors must be closed")
        _unique(values, "allowed_constructors")


@dataclass(frozen=True, init=False)
class PrimitiveParameterContract:
    ordinal: int
    name: str
    configuration_kind: ConfigurationValueKind
    literal_execution_kind: ExecutionTypeReference | None
    required: bool
    nullable: bool
    minimum_cardinality: int | None
    maximum_cardinality: int | None
    unique_members: bool | None
    order_significant: bool
    allowed_literals: tuple[object, ...]
    authority_reference: NormativeAuthorityReference | None
    binding_rule: ParameterBindingRule
    cross_parameter_constraints: tuple[CrossParameterConstraint, ...]

    def __init__(
        self, ordinal: int, name: str, configuration_kind: ConfigurationValueKind,
        literal_execution_kind: ExecutionTypeReference | None = None,
        required: bool | None = None, nullable: bool | None = None,
        minimum_cardinality: int | None = None, maximum_cardinality: int | None = None,
        unique_members: bool | None = None, order_significant: bool | None = None,
        allowed_literals: tuple[object, ...] | None = None,
        authority_reference: NormativeAuthorityReference | None = None,
        binding_rule: ParameterBindingRule | str | None = None,
        cross_parameter_constraints: tuple[CrossParameterConstraint | str, ...] = (),
    ) -> None:
        if type(binding_rule) is str:
            binding_rule = ParameterBindingRule(binding_rule)
        constraints = tuple(
            CrossParameterConstraint(value) if type(value) is str else value
            for value in cross_parameter_constraints
        )
        for field, value in (
            ("ordinal", ordinal), ("name", name), ("configuration_kind", configuration_kind),
            ("literal_execution_kind", literal_execution_kind), ("required", required),
            ("nullable", nullable), ("minimum_cardinality", minimum_cardinality),
            ("maximum_cardinality", maximum_cardinality), ("unique_members", unique_members),
            ("order_significant", order_significant), ("allowed_literals", allowed_literals),
            ("authority_reference", authority_reference), ("binding_rule", binding_rule),
            ("cross_parameter_constraints", constraints),
        ):
            object.__setattr__(self, field, value)
        self.__post_init__()

    def __post_init__(self) -> None:
        _positive_int(self.ordinal, "ordinal")
        _exact_string(self.name, "name")
        if type(self.configuration_kind) is not ConfigurationValueKind:
            raise TypeError("configuration_kind must be ConfigurationValueKind")
        if self.literal_execution_kind is not None and type(self.literal_execution_kind) is not ExecutionTypeReference:
            raise TypeError("literal_execution_kind must be ExecutionTypeReference or None")
        _exact_bool(self.required, "required")
        _exact_bool(self.nullable, "nullable")
        minimum = _optional_nonnegative(self.minimum_cardinality, "minimum_cardinality")
        maximum = _optional_nonnegative(self.maximum_cardinality, "maximum_cardinality")
        if minimum is not None and maximum is not None and maximum < minimum:
            raise PrimitiveContractValidationError("maximum cardinality precedes minimum")
        if self.unique_members is not None:
            _exact_bool(self.unique_members, "unique_members")
        _exact_bool(self.order_significant, "order_significant")
        literals = () if self.allowed_literals is None else _tuple(self.allowed_literals, "allowed_literals")
        constraints = _tuple(self.cross_parameter_constraints, "cross_parameter_constraints")
        if any(type(value) is not CrossParameterConstraint for value in constraints):
            raise TypeError("cross constraints must be closed")
        _unique(literals, "allowed_literals")
        _unique(constraints, "cross_parameter_constraints")
        if self.authority_reference is not None and type(self.authority_reference) is not NormativeAuthorityReference:
            raise TypeError("authority_reference must be NormativeAuthorityReference or None")
        if type(self.binding_rule) is not ParameterBindingRule:
            raise TypeError("binding_rule must be a closed rule")


@dataclass(frozen=True)
class PrimitiveContract:
    primitive_id: PrimitiveId
    contract_version: int
    semantic_family: SemanticFamily
    ordered_parameters: tuple[PrimitiveParameterContract, ...]
    ordered_input_contracts: tuple[PrimitiveInputContract, ...]
    generic_metadata: tuple[GenericMetadata, ...]
    output_contract: PrimitiveOutputContract
    determinism: DeterminismClass
    evidence_requirement: EvidenceRequirement
    allowed_failures: tuple[A7FailureCode, ...]
    ordering_semantics: OrderingSemantics
    resource_policy_binding: ResourcePolicyBinding
    normative_authorities: tuple[AuthorityReference, ...]
    historical_parameter_supersession: HistoricalParameterDisposition
    invariants: tuple[str, ...]

    @property
    def generic_bindings(self) -> tuple[GenericMetadata, ...]:
        """Read-only legacy view; generic_metadata remains the sole stored owner."""
        return self.generic_metadata

    def __post_init__(self) -> None:
        if type(self.primitive_id) is not PrimitiveId:
            raise TypeError("primitive_id must be PrimitiveId")
        _positive_int(self.contract_version, "contract_version")
        if type(self.semantic_family) is not SemanticFamily:
            raise TypeError("semantic_family must be SemanticFamily")
        parameters = _tuple(self.ordered_parameters, "ordered_parameters")
        inputs = _tuple(self.ordered_input_contracts, "ordered_input_contracts")
        generics = _tuple(self.generic_metadata, "generic_metadata")
        failures = _tuple(self.allowed_failures, "allowed_failures")
        authorities = _tuple(self.normative_authorities, "normative_authorities")
        invariants = _tuple(self.invariants, "invariants")
        if any(type(v) is not PrimitiveParameterContract for v in parameters):
            raise TypeError("ordered_parameters contains invalid carrier")
        if any(type(v) is not PrimitiveInputContract for v in inputs):
            raise TypeError("ordered_input_contracts contains invalid carrier")
        if any(type(v) is not GenericMetadata for v in generics):
            raise TypeError("generic_metadata contains invalid carrier")
        if type(self.output_contract) is not PrimitiveOutputContract:
            raise TypeError("output_contract must be PrimitiveOutputContract")
        if type(self.determinism) is not DeterminismClass or type(self.evidence_requirement) is not EvidenceRequirement:
            raise TypeError("invalid determinism or evidence requirement")
        if any(type(v) is not A7FailureCode for v in failures):
            raise TypeError("allowed_failures contains invalid carrier")
        if type(self.ordering_semantics) is not OrderingSemantics or type(self.resource_policy_binding) is not ResourcePolicyBinding:
            raise TypeError("invalid ordering or resource policy")
        if any(type(v) not in (AuthorityReference, NormativeAuthorityReference) for v in authorities):
            raise TypeError("normative_authorities contains invalid carrier")
        if type(self.historical_parameter_supersession) is not HistoricalParameterDisposition:
            raise TypeError("invalid historical disposition")
        if any(type(v) is not str or not v for v in invariants):
            raise TypeError("invariants must contain exact nonempty strings")
        if tuple(v.ordinal for v in parameters) != tuple(range(1, len(parameters) + 1)):
            raise PrimitiveContractValidationError("parameter ordinals are not contiguous")
        if tuple(v.ordinal for v in inputs) != tuple(range(1, len(inputs) + 1)):
            raise PrimitiveContractValidationError("input ordinals are not contiguous")
        _unique(tuple(v.name for v in parameters), "parameter names")
        _unique(failures, "allowed_failures")
        _unique(authorities, "normative_authorities")
        _unique(invariants, "invariants")
