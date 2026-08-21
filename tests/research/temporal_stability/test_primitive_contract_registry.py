from __future__ import annotations

import ast
from dataclasses import FrozenInstanceError, fields, is_dataclass, replace
from enum import Enum
import hashlib
import importlib
import inspect
import json
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[3]
AUTHORITY = ROOT / "results/generation_2_temporal_stability_reconciliation_semantics_closure_r6_ff5c553_5fa5f343/closed_primitive_contracts.json"
DOMAIN_PATH = ROOT / "src/research/temporal_stability/primitive_contract_domain.py"
REGISTRY_PATH = ROOT / "src/research/temporal_stability/primitive_contract_registry.py"
AUTHORITY_SHA256 = "7e0be3b0089629ff0b55678ea89f6da61f365eefbd7ca73cafb448a5f3ddddf2"
TRANSCRIPTION_AUTHORITY = ROOT / "results/generation_2_temporal_stability_reconciliation_semantics_closure_r6_ff5c553_5fa5f343/a7_registry_transcription_closure.json"
TRANSCRIPTION_AUTHORITY_SHA256 = "eb6f025f47f1b25b3eb7c116d6c7355339021ca6f65cba543dab68edde5457c6"

PRIMITIVE_IDS = (
    "BOOLEAN_ALL", "BOOLEAN_FALSE_TO_INTEGER", "BUILD_PACKAGE_TREE",
    "CLASSIFY_DUPLICATE_GROUPS", "COMPARE_MANIFEST_TREE",
    "COMPARE_PACKAGE_TREES", "COMPARE_SCALAR", "COMPARE_SEQUENCE",
    "COUNT_ROWS", "COUNT_UNIQUE", "EXPAND_EXPECTED_CROSS_PRODUCT",
    "FILTER_DUPLICATE_CLASS", "FILTER_TABLE", "GROUP_DISTINCT_COUNT",
    "GROUP_TABLE", "INNER_JOIN", "INTEGER_ADD", "JSON_POINTER_GET",
    "LOAD_COMPARATIVE_SNAPSHOT", "LOAD_CSV_TYPED",
    "LOAD_EXTERNAL_ATTESTATION", "LOAD_JSON_TYPED",
    "LOAD_VALIDATED_FUTURE_PACKAGE_JSON_MEMBER", "LOAD_RAW_BYTES",
    "RENDER_MARKDOWN_TEMPLATE", "SET_DIFFERENCE", "SHA256_BYTES",
    "SUM_INTEGER", "TABLE_TO_SET", "VALIDATE_ENUM",
    "VALIDATE_FAMILY_MAPPING", "VALIDATE_PARENT_EDGE_IDENTITY",
    "LOAD_VALIDATED_MANIFEST_TREE",
)
DOMAIN_ALL = (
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
REGISTRY_ALL = (
    "get_primitive_contract", "get_primitive_contract_authority_identity",
    "get_primitive_contracts", "get_primitive_registry_version",
)
FAILURES = (
    "CONTRACT_UNAVAILABLE", "PARAMETER_SCHEMA_FAILURE", "INPUT_TYPE_FAILURE",
    "CARDINALITY_FAILURE", "VALUE_FAILURE", "CONFLICT_FAILURE",
    "UNSUPPORTED_EVIDENCE", "NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS",
    "RESOURCE_LIMIT_FAILURE",
)
RESOURCE_PRIMITIVES = {
    "EXPAND_EXPECTED_CROSS_PRODUCT", "INNER_JOIN", "GROUP_TABLE",
    "GROUP_DISTINCT_COUNT", "LOAD_RAW_BYTES", "BUILD_PACKAGE_TREE",
    "COMPARE_PACKAGE_TREES", "COMPARE_MANIFEST_TREE",
    "RENDER_MARKDOWN_TEMPLATE", "LOAD_VALIDATED_MANIFEST_TREE",
}
LOADER_PARAMETERS = {
    "BUILD_PACKAGE_TREE": (), "LOAD_CSV_TYPED": (), "LOAD_JSON_TYPED": (),
    "LOAD_VALIDATED_FUTURE_PACKAGE_JSON_MEMBER": (),
    "LOAD_RAW_BYTES": (), "LOAD_EXTERNAL_ATTESTATION": (),
    "LOAD_COMPARATIVE_SNAPSHOT": ("member_role",),
    "LOAD_VALIDATED_MANIFEST_TREE": (),
}
LEGACY_PARAMETERS = {
    "artifact_path", "path", "schema", "csv", "encoding",
    "duplicate_object_keys", "duplicate_policy", "null_policy", "source_id",
    "scientific_run_identity", "independent_execution_id",
}


def _modules():
    try:
        domain = importlib.import_module(
            "src.research.temporal_stability.primitive_contract_domain"
        )
        registry = importlib.import_module(
            "src.research.temporal_stability.primitive_contract_registry"
        )
    except ModuleNotFoundError as error:
        pytest.fail(f"A7.1 production boundary is missing: {error}")
    return domain, registry


def _authority() -> dict[str, object]:
    raw = AUTHORITY.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == AUTHORITY_SHA256
    return json.loads(raw)


def _transcription_authority() -> dict[str, object]:
    raw = TRANSCRIPTION_AUTHORITY.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == TRANSCRIPTION_AUTHORITY_SHA256
    return json.loads(raw)


def _value(value: object) -> object:
    return value.value if isinstance(value, Enum) else value


def _frozen(value: object) -> object:
    if type(value) is list:
        return tuple(_frozen(item) for item in value)
    if type(value) is dict:
        return tuple((key, _frozen(item)) for key, item in value.items())
    return value


def _type_projection(reference: object) -> tuple[object, ...]:
    return (
        _value(reference.constructor),
        _value(reference.execution_kind) if reference.execution_kind is not None else None,
        tuple(_type_projection(argument) for argument in reference.arguments),
        reference.generic_symbol,
        reference.specialization,
    )


def _authority_projection(reference: object) -> tuple[object, ...]:
    return tuple(
        _value(getattr(reference, field))
        for field in _transcription_authority()["authority_reference_model"]["fields"]
    )


def _parameter_projection(parameter: object) -> dict[str, object]:
    authority = _transcription_authority()
    reference_symbols = {
        tuple(_frozen(binding["reference"][field]) for field in authority["authority_reference_model"]["fields"]): binding["symbol"]
        for binding in authority["authority_reference_bindings"]
    }
    reference = parameter.authority_reference
    symbol = None if reference is None else reference_symbols[tuple(_frozen(item) for item in _authority_projection(reference))]
    return {
        "ordinal": parameter.ordinal,
        "name": parameter.name,
        "configuration_kind": _value(parameter.configuration_kind),
        "literal_execution_kind": (
            None if parameter.literal_execution_kind is None
            else parameter.literal_execution_kind.canonical_expression
        ),
        "required": parameter.required,
        "nullable": parameter.nullable,
        "minimum_cardinality": parameter.minimum_cardinality,
        "maximum_cardinality": parameter.maximum_cardinality,
        "unique_members": parameter.unique_members,
        "order_significant": parameter.order_significant,
        "allowed_literals": None if parameter.allowed_literals is None else list(parameter.allowed_literals),
        "authority_reference_symbol": symbol,
        "binding_rule": _value(parameter.binding_rule),
        "cross_parameter_constraints": [_value(item) for item in parameter.cross_parameter_constraints],
    }


def _enum_values(enum_type: type[Enum]) -> tuple[str, ...]:
    return tuple(member.value for member in enum_type)


def test_domain_public_api_is_exact() -> None:
    domain, _ = _modules()
    assert domain.__all__ == DOMAIN_ALL


def test_registry_public_api_and_signatures_are_exact() -> None:
    _, registry = _modules()
    assert registry.__all__ == REGISTRY_ALL
    assert tuple(inspect.signature(registry.get_primitive_contracts).parameters) == ()
    assert tuple(inspect.signature(registry.get_primitive_registry_version).parameters) == ()
    assert tuple(inspect.signature(registry.get_primitive_contract_authority_identity).parameters) == ()
    assert tuple(inspect.signature(registry.get_primitive_contract).parameters) == ("primitive_id",)


def test_primitive_id_inventory_is_exact() -> None:
    domain, _ = _modules()
    assert _enum_values(domain.PrimitiveId) == PRIMITIVE_IDS
    assert len(domain.PrimitiveId.__members__) == 33


def test_registry_order_version_and_identity_are_exact() -> None:
    _, registry = _modules()
    contracts = registry.get_primitive_contracts()
    assert type(contracts) is tuple
    assert tuple(contract.primitive_id.value for contract in contracts) == PRIMITIVE_IDS
    assert registry.get_primitive_registry_version() == 1
    assert registry.get_primitive_contract_authority_identity() == f"sha256:{AUTHORITY_SHA256}"
    assert registry.get_primitive_contracts() is contracts


@pytest.mark.parametrize(
    "name, expected",
    [
        ("AuthorityReference", ("authority_kind", "authority_identity", "version_field", "version")),
        ("ExecutionTypeReference", ("constructor", "execution_kind", "arguments", "generic_symbol", "specialization")),
        ("PrimitiveInputContract", ("ordinal", "accepted_types", "variadic", "minimum_arity", "maximum_arity")),
        ("PrimitiveOutputContract", ("output_type", "schema_rule")),
        ("GenericBinding", ("symbol", "binding_source", "invariant", "allowed_constructors")),
        ("PrimitiveParameterContract", ("ordinal", "name", "configuration_kind", "literal_execution_kind", "required", "nullable", "minimum_cardinality", "maximum_cardinality", "unique_members", "order_significant", "allowed_literals", "authority_reference", "binding_rule", "cross_parameter_constraints")),
        ("PrimitiveContract", ("primitive_id", "contract_version", "semantic_family", "ordered_parameters", "ordered_input_contracts", "generic_metadata", "output_contract", "determinism", "evidence_requirement", "allowed_failures", "ordering_semantics", "resource_policy_binding", "normative_authorities", "historical_parameter_supersession", "invariants")),
    ],
)
def test_frozen_dataclass_field_inventories(name: str, expected: tuple[str, ...]) -> None:
    domain, _ = _modules()
    cls = getattr(domain, name)
    assert is_dataclass(cls)
    assert cls.__dataclass_params__.frozen
    assert tuple(field.name for field in fields(cls)) == expected


def test_a7_failure_inventory_is_exact_and_separate_from_a1() -> None:
    domain, _ = _modules()
    assert _enum_values(domain.A7FailureCode) == FAILURES
    assert "EXECUTION_FAILURE" not in domain.A7FailureCode.__members__
    from src.research.temporal_stability.source_contract_domain import A1FailureCode
    assert domain.A7FailureCode is not A1FailureCode


def test_authority_reference_is_exact_and_fail_closed() -> None:
    domain, _ = _modules()
    valid = domain.AuthorityReference("KIND", "sha256:" + "a" * 64, "contract_version", 1)
    with pytest.raises(FrozenInstanceError):
        valid.version = 2
    for identity in ("a" * 64, "sha256:" + "A" * 64, "sha256:short"):
        with pytest.raises((TypeError, ValueError)):
            domain.AuthorityReference("KIND", identity, "contract_version", 1)
    for version in (True, 0, -1):
        with pytest.raises((TypeError, ValueError)):
            domain.AuthorityReference("KIND", "sha256:" + "a" * 64, "contract_version", version)


def test_parameter_contract_rejects_mutability_and_invalid_ordinals() -> None:
    domain, _ = _modules()
    kind = next(iter(domain.ConfigurationValueKind))
    kwargs = dict(ordinal=1, name="p", configuration_kind=kind, required=True,
                  nullable=False, minimum_cardinality=None, maximum_cardinality=None,
                  unique_members=None, order_significant=False, allowed_literals=(),
                  authority_reference=None, binding_rule="EXACT_BOOLEAN",
                  cross_parameter_constraints=())
    value = domain.PrimitiveParameterContract(**kwargs)
    assert value == domain.PrimitiveParameterContract(**kwargs)
    for invalid in (True, 0, -1):
        with pytest.raises((TypeError, ValueError)):
            domain.PrimitiveParameterContract(**(kwargs | {"ordinal": invalid}))
    with pytest.raises((TypeError, ValueError)):
        domain.PrimitiveParameterContract(**(kwargs | {"allowed_literals": []}))
    with pytest.raises((TypeError, ValueError)):
        domain.PrimitiveParameterContract(**(kwargs | {"cross_parameter_constraints": ["X"]}))


def test_execution_type_reference_rejects_open_shorthand() -> None:
    domain, _ = _modules()
    for token in ("Any", "Value", "Scalar", "Mapping", "object"):
        with pytest.raises((TypeError, ValueError)):
            domain.ExecutionTypeReference(token, None, (), None, None)


def test_registry_parameter_inventories_match_authority() -> None:
    _, registry = _modules()
    expected = {
        item["primitive_id"]: tuple(entry.split(":", 1)[0] for entry in item["ordered_parameters"])
        for item in _authority()["primitive_contracts"]
    }
    observed = {
        contract.primitive_id.value: tuple(parameter.name for parameter in contract.ordered_parameters)
        for contract in registry.get_primitive_contracts()
    }
    assert observed == expected
    assert len(observed) == 33


def test_loader_parameter_supersession_is_exact() -> None:
    _, registry = _modules()
    for primitive_id, expected in LOADER_PARAMETERS.items():
        contract = registry.get_primitive_contract(primitive_id)
        names = tuple(parameter.name for parameter in contract.ordered_parameters)
        assert names == expected
        assert LEGACY_PARAMETERS.isdisjoint(names)


def test_execution_carrier_regressions_are_closed() -> None:
    domain, registry = _modules()
    assert "EXTERNAL_ATTESTATION" not in domain.ExecutionValueKind.__members__
    assert "AUTHORITY_QUALIFIED_TEMPLATE" not in domain.ExecutionValueKind.__members__
    assert "AUTHORITY_QUALIFIED_SLOTS" not in domain.ExecutionValueKind.__members__
    loaded = registry.get_primitive_contract("LOAD_EXTERNAL_ATTESTATION")
    assert loaded.ordered_input_contracts[0].accepted_types[0].execution_kind.value == "VALIDATED_EXTERNAL_ATTESTATION"
    assert loaded.output_contract.output_type.execution_kind.value == "VALIDATED_EXTERNAL_ATTESTATION"
    rendered = registry.get_primitive_contract("RENDER_MARKDOWN_TEMPLATE")
    assert tuple(item.accepted_types[0].execution_kind.value for item in rendered.ordered_input_contracts) == ("JSON_OBJECT", "JSON_OBJECT")
    assert tuple(item.accepted_types[0].specialization for item in rendered.ordered_input_contracts) == ("MarkdownTemplateCatalogSchema", "RenderSlotPayloadSchema")


def test_json_pointer_union_is_closed_and_contains_attestation() -> None:
    domain, registry = _modules()
    contract = registry.get_primitive_contract("JSON_POINTER_GET")
    input_contract = contract.ordered_input_contracts[0]
    assert len(input_contract.accepted_types) == 1
    union_type = input_contract.accepted_types[0]
    assert union_type.constructor is domain.TypeConstructor.CLOSED_UNION
    assert union_type.execution_kind is None
    assert union_type.generic_symbol is None
    values = tuple(item.execution_kind.value for item in union_type.arguments)
    assert values == ("JSON_NULL", "JSON_BOOLEAN", "JSON_INTEGER", "JSON_BINARY64", "JSON_STRING", "JSON_ARRAY", "JSON_OBJECT", "VALIDATED_EXTERNAL_ATTESTATION")
    assert all("Mapping" not in value and "object" not in value for value in values)


def test_failure_determinism_and_resource_bindings_match_authority() -> None:
    _, registry = _modules()
    authority = {item["primitive_id"]: item for item in _authority()["primitive_contracts"]}
    for contract in registry.get_primitive_contracts():
        expected = authority[contract.primitive_id.value]
        assert tuple(value.value for value in contract.allowed_failures) == tuple(expected["allowed_failures"])
        assert contract.determinism.value == expected["determinism"]
        expected_resource = expected["resource_policy_binding"]
        assert contract.resource_policy_binding.value == expected_resource
    governed = {contract.primitive_id.value for contract in registry.get_primitive_contracts() if contract.resource_policy_binding.value != "NONE"}
    assert governed == RESOURCE_PRIMITIVES


def test_lookup_is_exact_and_never_fuzzy() -> None:
    domain, registry = _modules()
    expected = registry.get_primitive_contract(domain.PrimitiveId.COUNT_ROWS)
    assert registry.get_primitive_contract("COUNT_ROWS") is expected
    class Text(str):
        pass
    class Other(str, Enum):
        COUNT_ROWS = "COUNT_ROWS"
    for bad in (Text("COUNT_ROWS"), Other.COUNT_ROWS, b"COUNT_ROWS", None, 1):
        with pytest.raises(TypeError):
            registry.get_primitive_contract(bad)
    for unknown in ("count_rows", " COUNT_ROWS", "COUNT_ROWS ", "UNKNOWN"):
        with pytest.raises(KeyError):
            registry.get_primitive_contract(unknown)


def test_registry_contracts_are_deeply_immutable() -> None:
    _, registry = _modules()
    contracts = registry.get_primitive_contracts()
    assert type(contracts) is tuple
    contract = contracts[0]
    with pytest.raises(FrozenInstanceError):
        contract.contract_version = 2
    assert all(type(value) is tuple for value in (contract.ordered_parameters, contract.ordered_input_contracts, contract.generic_bindings, contract.allowed_failures, contract.normative_authorities, contract.invariants))


def test_registry_validator_rejects_inventory_mutations() -> None:
    _, registry = _modules()
    validator = getattr(registry, "_validate_registry")
    contracts = registry.get_primitive_contracts()
    validator(contracts)
    mutations = (contracts[:-1], contracts + (contracts[0],), (contracts[1], contracts[0], *contracts[2:]), (replace(contracts[0], contract_version=2), *contracts[1:]))
    for mutation in mutations:
        with pytest.raises((TypeError, ValueError, RuntimeError)):
            validator(tuple(mutation))


def test_production_modules_have_no_filesystem_or_forbidden_dependencies() -> None:
    _modules()
    forbidden_import_roots = {"json", "pandas", "numpy", "pyarrow"}
    forbidden_import_prefixes = ("src.research.analysis",)
    for path in (DOMAIN_PATH, REGISTRY_PATH):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.append(node.module)
        assert not (set(name.split(".")[0] for name in imports) & forbidden_import_roots)
        assert not any(name.startswith(forbidden_import_prefixes) for name in imports)
        calls = {node.func.id for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)}
        assert "open" not in calls


def test_no_primitive_or_evaluator_functions_are_defined() -> None:
    _modules()
    forbidden = {"boolean_all", "inner_join", "filter_table", "execute_primitive", "evaluate", "run_reconciliation"}
    for path in (DOMAIN_PATH, REGISTRY_PATH):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = {node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        assert forbidden.isdisjoint(names)


def test_static_transcription_matches_frozen_authority_inventory() -> None:
    _, registry = _modules()
    authority = _authority()
    contracts = registry.get_primitive_contracts()
    assert authority["primitive_order"] == [contract.primitive_id.value for contract in contracts]
    assert authority["coverage"]["primitive_contracts"] == len(contracts) == 33
    assert all(contract.contract_version == 1 for contract in contracts)
    assert authority["coverage"]["historical_parameter_properties_accounted"] == 48


def test_public_registry_exposes_no_mapping_or_index() -> None:
    _, registry = _modules()
    assert registry.__all__ == REGISTRY_ALL
    assert not any("map" in name.lower() or "index" in name.lower() for name in registry.__all__)


def test_transcription_authority_identity_and_registry_constants_are_exact() -> None:
    _, registry = _modules()
    authority = _transcription_authority()
    assert authority["authority_kind"] == "MDE_A7_REGISTRY_TRANSCRIPTION_CLOSURE"
    assert authority["schema_version"] == 1
    assert authority["transcription_contract_version"] == 1
    assert registry._TRANSCRIPTION_AUTHORITY_KIND == authority["authority_kind"]
    assert registry._TRANSCRIPTION_SCHEMA_VERSION == authority["schema_version"]
    assert registry._TRANSCRIPTION_CONTRACT_VERSION == authority["transcription_contract_version"]
    assert registry._TRANSCRIPTION_AUTHORITY_IDENTITY == f"sha256:{TRANSCRIPTION_AUTHORITY_SHA256}"


def test_normative_authority_reference_selector_model_is_exact_and_fail_closed() -> None:
    domain, _ = _modules()
    authority = _transcription_authority()
    cls = domain.NormativeAuthorityReference
    assert tuple(field.name for field in fields(cls)) == tuple(authority["authority_reference_model"]["fields"])
    selector_kind = domain.AuthoritySelectorKind.JSON_POINTER
    valid = cls("KIND", "sha256:" + "a" * 64, "contract_version", 1,
                selector_kind, "/normalized_record_equality_contract")
    assert valid.selector_value == "/normalized_record_equality_contract"
    invalid = (
        (domain.AuthoritySelectorKind.WHOLE_AUTHORITY, "/not-null"),
        (domain.AuthoritySelectorKind.JSON_POINTER, "not-a-pointer"),
        (domain.AuthoritySelectorKind.SOURCE_CONTRACT_SET, ()),
        (domain.AuthoritySelectorKind.SOURCE_CONTRACT_SET, ("S08", "S08")),
    )
    for selector, value in invalid:
        with pytest.raises((TypeError, ValueError)):
            cls("KIND", "sha256:" + "a" * 64, "contract_version", 1, selector, value)
    with pytest.raises((TypeError, ValueError)):
        cls("KIND", "sha256:" + "a" * 64, None, 1,
            domain.AuthoritySelectorKind.WHOLE_AUTHORITY, None)


def test_all_fifteen_authority_bindings_are_exact_including_parameter_only_binding() -> None:
    _, registry = _modules()
    authority = _transcription_authority()
    expected = {
        binding["symbol"]: tuple(_frozen(binding["reference"][field]) for field in authority["authority_reference_model"]["fields"])
        for binding in authority["authority_reference_bindings"]
    }
    contracts = registry.get_primitive_contracts()
    observed = {
        reference.symbol: _authority_projection(reference)
        for contract in contracts
        for reference in contract.normative_authorities
    }
    observed.update({
        parameter.authority_reference.symbol: _authority_projection(parameter.authority_reference)
        for contract in contracts
        for parameter in contract.ordered_parameters
        if parameter.authority_reference is not None
    })
    assert observed == expected
    assert len(observed) == 15
    signed_zero = registry.get_primitive_contract("CLASSIFY_DUPLICATE_GROUPS").ordered_parameters[2]
    assert signed_zero.authority_reference.symbol == "NORMALIZED_RECORD_EQUALITY_CONTRACT"
    assert signed_zero.authority_reference.selector_value == "/normalized_record_equality_contract"


def test_unknown_authority_symbols_are_rejected_without_fallback_or_normalization() -> None:
    _, registry = _modules()
    resolver = registry._resolve_authority_reference
    for symbol in ("UNKNOWN", "semantic_core", " SEMANTIC_CORE", "SEMANTIC_CORE ", ""):
        with pytest.raises((KeyError, ValueError)):
            resolver(symbol)


def test_all_thirty_six_parameter_records_are_explicit_and_exact() -> None:
    _, registry = _modules()
    authority = _transcription_authority()
    expected = {
        (item["primitive_id"], item["ordinal"]): {key: value for key, value in item.items() if key != "primitive_id"}
        for item in authority["parameter_metadata_expansion"]
    }
    observed = {
        (contract.primitive_id.value, parameter.ordinal): _parameter_projection(parameter)
        for contract in registry.get_primitive_contracts()
        for parameter in contract.ordered_parameters
    }
    assert observed == expected
    assert len(observed) == authority["coverage"]["executable_parameter_occurrences"] == 36


def test_literal_domains_and_closed_parameter_vocabularies_are_exact() -> None:
    domain, registry = _modules()
    authority = _transcription_authority()
    observed_domains = {}
    for contract in registry.get_primitive_contracts():
        for parameter in contract.ordered_parameters:
            if parameter.name in authority["parameter_literal_domains"] and parameter.name != "allowed":
                observed_domains[parameter.name] = list(parameter.allowed_literals)
    assert observed_domains == {
        key: value for key, value in authority["parameter_literal_domains"].items() if key != "allowed"
    }
    assert _enum_values(domain.ParameterBindingRule) == tuple(authority["binding_rule_vocabulary"])
    assert _enum_values(domain.CrossParameterConstraint) == tuple(
        item["token"] for item in authority["cross_parameter_constraint_vocabulary"]
    )
    for cls, unknown in ((domain.ParameterBindingRule, "UNKNOWN_RULE"),
                         (domain.CrossParameterConstraint, "UNKNOWN_CONSTRAINT")):
        with pytest.raises(ValueError):
            cls(unknown)


def test_structured_types_are_lossless_recursive_and_specializations_are_closed() -> None:
    domain, registry = _modules()
    csv_type = registry.get_primitive_contract("LOAD_CSV_TYPED").ordered_input_contracts[0].accepted_types[0]
    json_type = registry.get_primitive_contract("LOAD_JSON_TYPED").ordered_input_contracts[0].accepted_types[0]
    grouped = registry.get_primitive_contract("GROUP_TABLE").output_contract.output_type
    assert csv_type.canonical_expression == "VALIDATED_PHYSICAL_DATASET<CSV,S>"
    assert json_type.canonical_expression == "VALIDATED_PHYSICAL_DATASET<JSON,S>"
    assert grouped.canonical_expression == "GROUPED_TABLE<S,K>"
    nested = registry.get_primitive_contract("EXPAND_EXPECTED_CROSS_PRODUCT").ordered_input_contracts[0].accepted_types[0]
    assert nested.canonical_expression == "CLOSED_UNION<MATHEMATICAL_SET<ROW<S>>,ORDERED_SEQUENCE<E>>"
    assert _type_projection(nested)[2]
    for specialization in ("ROW<P>", "S,K", "A1_RESOLVED_SCHEMA", "UNKNOWN"):
        with pytest.raises((TypeError, ValueError)):
            domain.ExecutionTypeReference(domain.TypeConstructor.EXACT, domain.ExecutionValueKind.TABLE,
                                          (), None, specialization)


def test_expected_type_is_a_parameter_bound_output_not_an_integer_specialization() -> None:
    domain, registry = _modules()
    output = registry.get_primitive_contract("JSON_POINTER_GET").output_contract.output_type
    assert output.constructor is domain.TypeConstructor.PARAMETER_BOUND_OUTPUT
    assert output.parameter_name == "expected_type"
    assert tuple((literal, kind.value) for literal, kind in output.parameter_mapping) == (
        ("INTEGER", "INTEGER"), ("SHA256_HEX", "SHA256_HEX")
    )
    assert output.specialization is None


def test_generic_metadata_is_structured_complete_and_closed() -> None:
    domain, registry = _modules()
    authority = _transcription_authority()
    observed = []
    for contract in registry.get_primitive_contracts():
        for entry in contract.generic_metadata:
            observed.append({
                "primitive_id": contract.primitive_id.value,
                "raw_entry": entry.raw_entry,
                "kind": entry.kind.value,
                "subjects": list(entry.subjects),
                "relation": entry.relation.value,
                "target": list(entry.target) if type(entry.target) is tuple else entry.target,
            })
    assert observed == authority["generic_symbol_bindings"]
    assert len(observed) == authority["coverage"]["generic_raw_entry_occurrences"] == 30
    assert len({entry["raw_entry"] for entry in observed}) == 23
    type_variables = {subject for entry in observed for subject in entry["subjects"] if subject in {"S", "E", "K", "L", "R", "J", "P"}}
    assert type_variables == {"S", "E", "K", "L", "R", "J", "P"}
    assert _enum_values(domain.GenericMetadataKind) == tuple(authority["generic_metadata_classes"])
    assert _enum_values(domain.GenericMetadataRelation) == tuple(authority["generic_metadata_relations"])


@pytest.mark.parametrize("case", (
    "undeclared", "output_only", "duplicate", "unresolved", "unused",
))
def test_registry_validator_rejects_invalid_generic_closure(case: str) -> None:
    domain, registry = _modules()
    contract = registry.get_primitive_contract("COMPARE_SCALAR")
    metadata = list(contract.generic_metadata)
    if case == "duplicate":
        metadata.append(metadata[0])
    elif case == "unused":
        metadata.append(_third_red_unsafe_frozen_dataclass_copy(metadata[0], subjects=("P",)))
    elif case == "output_only":
        metadata[0] = _third_red_unsafe_frozen_dataclass_copy(metadata[0], subjects=("J",))
    elif case == "unresolved":
        metadata[0] = _third_red_unsafe_frozen_dataclass_copy(metadata[0], target="missing")
    else:
        input_type = domain.ExecutionTypeReference(domain.TypeConstructor.GENERIC, None, (), "P", None)
        inputs = (replace(contract.ordered_input_contracts[0], accepted_types=(input_type,)), *contract.ordered_input_contracts[1:])
        contract = replace(contract, ordered_input_contracts=inputs)
    if case != "undeclared":
        contract = replace(contract, generic_metadata=tuple(metadata))
    contracts = tuple(contract if item.primitive_id == contract.primitive_id else item for item in registry.get_primitive_contracts())
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        registry._validate_registry(contracts)


def test_canonical_projection_covers_all_thirty_two_contracts_and_all_fields() -> None:
    _, registry = _modules()
    authority = _transcription_authority()
    projections = tuple(registry._canonical_contract_projection(contract) for contract in registry.get_primitive_contracts())
    assert len(projections) == 33
    assert all(tuple(item[0] for item in projection) == tuple(authority["canonical_projection_contract"]["fields"])
               for projection in projections)
    assert json.dumps(projections, sort_keys=True)
    assert projections == tuple(registry._canonical_contract_projection(contract)
                                for contract in registry.get_primitive_contracts())


@pytest.mark.parametrize("field", (
    "ordered_parameters", "ordered_input_contracts", "output_contract",
    "allowed_failures", "determinism", "resource_policy_binding",
    "normative_authorities", "historical_parameter_supersession", "invariants",
))
def test_private_registry_validator_rejects_every_contract_dimension_mutation(field: str) -> None:
    _, registry = _modules()
    contracts = registry.get_primitive_contracts()
    contract = contracts[0]
    replacements = {
        "ordered_parameters": (),
        "ordered_input_contracts": (),
        "output_contract": contracts[1].output_contract,
        "allowed_failures": (),
        "determinism": contracts[2].determinism,
        "resource_policy_binding": contracts[2].resource_policy_binding,
        "normative_authorities": (),
        "historical_parameter_supersession": contracts[2].historical_parameter_supersession,
        "invariants": ("MUTATED",),
    }
    mutation = (replace(contract, **{field: replacements[field]}), *contracts[1:])
    with pytest.raises((TypeError, ValueError, RuntimeError)):
        registry._validate_registry(mutation)


# Second-remediation RED: all expectations below are independently projected
# from the two frozen authorities rather than from production helpers.


def _closed_authority() -> dict[str, object]:
    return _authority()


def _parse_type_expression(expression: str) -> object:
    assert type(expression) is str and expression
    if "<" not in expression:
        return expression
    assert expression.endswith(">")
    constructor, payload = expression.split("<", 1)
    payload = payload[:-1]
    depth = 0
    start = 0
    arguments = []
    for index, character in enumerate(payload):
        if character == "<":
            depth += 1
        elif character == ">":
            depth -= 1
        elif character == "," and depth == 0:
            arguments.append(_parse_type_expression(payload[start:index]))
            start = index + 1
    arguments.append(_parse_type_expression(payload[start:]))
    return (constructor, *arguments)


def _observed_type_projection(reference: object) -> object:
    constructor = reference.constructor.value
    if constructor == "GENERIC":
        return reference.generic_symbol
    if constructor == "PARAMETER_BOUND_OUTPUT":
        return "EXPECTED_TYPE"
    arguments = tuple(_observed_type_projection(item) for item in reference.arguments)
    if constructor == "EXACT":
        head = reference.execution_kind.value
        if reference.specialization is not None:
            arguments = (reference.specialization, *arguments)
        return head if not arguments else (head, *arguments)
    return (constructor, *arguments)


def _authority_parameter_rows() -> dict[tuple[str, int], dict[str, object]]:
    return {
        (row["primitive_id"], row["ordinal"]): row
        for row in _transcription_authority()["parameter_metadata_expansion"]
    }


def _direct_parameter_projection(parameter: object) -> dict[str, object]:
    reference = parameter.authority_reference
    symbols = {
        tuple(_frozen(binding["reference"][field]) for field in _transcription_authority()["authority_reference_model"]["fields"]): binding["symbol"]
        for binding in _transcription_authority()["authority_reference_bindings"]
    }
    reference_symbol = None
    if reference is not None:
        reference_symbol = symbols[tuple(_frozen(item) for item in _authority_projection(reference))]
    literal_kind = parameter.literal_execution_kind
    return {
        "ordinal": parameter.ordinal,
        "name": parameter.name,
        "configuration_kind": parameter.configuration_kind.value,
        "literal_execution_kind": None if literal_kind is None else (
            literal_kind.canonical_expression
            if not hasattr(literal_kind, "constructor")
            else _observed_type_projection(literal_kind)
        ),
        "required": parameter.required,
        "nullable": parameter.nullable,
        "minimum_cardinality": parameter.minimum_cardinality,
        "maximum_cardinality": parameter.maximum_cardinality,
        "unique_members": parameter.unique_members,
        "order_significant": parameter.order_significant,
        "allowed_literals": None if parameter.allowed_literals is None else list(parameter.allowed_literals),
        "authority_reference_symbol": reference_symbol,
        "binding_rule": _value(parameter.binding_rule),
        "cross_parameter_constraints": [_value(item) for item in parameter.cross_parameter_constraints],
    }


def test_second_red_literal_execution_kind_is_a_real_frozen_field() -> None:
    domain, _ = _modules()
    names = tuple(field.name for field in fields(domain.PrimitiveParameterContract))
    assert names == (
        "ordinal", "name", "configuration_kind", "literal_execution_kind",
        "required", "nullable", "minimum_cardinality", "maximum_cardinality",
        "unique_members", "order_significant", "allowed_literals",
        "authority_reference", "binding_rule", "cross_parameter_constraints",
    )


def test_second_red_all_thirty_six_parameter_dimensions_are_direct_and_exact() -> None:
    _, registry = _modules()
    expected = {
        key: {field: value for field, value in row.items() if field != "primitive_id"}
        for key, row in _authority_parameter_rows().items()
    }
    observed = {
        (contract.primitive_id.value, parameter.ordinal): _direct_parameter_projection(parameter)
        for contract in registry.get_primitive_contracts()
        for parameter in contract.ordered_parameters
    }
    assert len(observed) == len(expected) == 36
    assert observed == expected


@pytest.mark.parametrize(
    "primitive_id,parameter_name,expected",
    (
        ("BOOLEAN_ALL", "minimum_inputs", "INTEGER"),
        ("COMPARE_MANIFEST_TREE", "manifest_excludes_self", "BOOLEAN"),
        ("VALIDATE_ENUM", "nullable", "BOOLEAN"),
        ("INNER_JOIN", "cardinality", "ENUM_VALUE"),
        ("VALIDATE_FAMILY_MAPPING", "mapping", None),
        ("SUM_INTEGER", "field", None),
    ),
)
def test_second_red_literal_execution_kind_examples_are_stored(
    primitive_id: str, parameter_name: str, expected: str | None,
) -> None:
    _, registry = _modules()
    parameter = next(
        item for item in registry.get_primitive_contract(primitive_id).ordered_parameters
        if item.name == parameter_name
    )
    assert "literal_execution_kind" in {field.name for field in fields(parameter)}
    observed = parameter.literal_execution_kind
    assert (None if observed is None else _observed_type_projection(observed)) == expected


def test_second_red_same_name_with_different_literal_kind_remains_distinct() -> None:
    domain, _ = _modules()
    base = dict(
        ordinal=1, name="same_name", configuration_kind=domain.ConfigurationValueKind.TYPED_LITERAL,
        required=True, nullable=False, minimum_cardinality=None,
        maximum_cardinality=None, unique_members=None, order_significant=False,
        allowed_literals=None, authority_reference=None,
        binding_rule=domain.ParameterBindingRule.EXACT_BOOLEAN,
        cross_parameter_constraints=(),
    )
    integer = domain.ExecutionTypeReference(domain.TypeConstructor.EXACT, domain.ExecutionValueKind.INTEGER, (), None, None)
    boolean = domain.ExecutionTypeReference(domain.TypeConstructor.EXACT, domain.ExecutionValueKind.BOOLEAN, (), None, None)
    left = domain.PrimitiveParameterContract(**base, literal_execution_kind=integer)
    right = domain.PrimitiveParameterContract(**base, literal_execution_kind=boolean)
    assert left != right


def test_second_red_parameter_transcription_has_no_name_inference_helpers() -> None:
    tree = ast.parse(REGISTRY_PATH.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    functions = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    assert "_LITERAL_EXECUTION_KINDS" not in DOMAIN_PATH.read_text(encoding="utf-8")
    assert "_PARAMETER_BASE" not in names
    assert "_legacy_parameter" not in functions


def test_second_red_all_structured_types_match_closed_authority_losslessly() -> None:
    _, registry = _modules()
    expected_contracts = {item["primitive_id"]: item for item in _closed_authority()["primitive_contracts"]}
    for contract in registry.get_primitive_contracts():
        expected = expected_contracts[contract.primitive_id.value]
        expected_inputs = []
        for expression in expected["ordered_input_contracts"]:
            parsed = _parse_type_expression(expression)
            if type(parsed) is tuple and parsed[0] == "VARIADIC":
                parsed = parsed[1]
            expected_inputs.append(parsed)
        observed_inputs = []
        for input_contract in contract.ordered_input_contracts:
            assert len(input_contract.accepted_types) == 1
            observed_inputs.append(_observed_type_projection(input_contract.accepted_types[0]))
        assert tuple(observed_inputs) == tuple(expected_inputs), contract.primitive_id.value
        assert _observed_type_projection(contract.output_contract.output_type) == _parse_type_expression(expected["output_contract"]), contract.primitive_id.value


@pytest.mark.parametrize(
    "primitive_id,expected_input,expected_output",
    (
        ("COMPARE_SCALAR", ("SCALAR", "S"), "BOOLEAN"),
        ("CLASSIFY_DUPLICATE_GROUPS", ("GROUPED_TABLE", "S", "K"), ("TABLE", ("DuplicateClassification", "K"))),
        ("GROUP_DISTINCT_COUNT", ("GROUPED_TABLE", "S", "K"), ("TABLE", ("GroupDistinctCount", "K"))),
        ("EXPAND_EXPECTED_CROSS_PRODUCT", ("CLOSED_UNION", ("MATHEMATICAL_SET", ("ROW", "S")), ("ORDERED_SEQUENCE", "E")), ("MATHEMATICAL_SET", ("ROW", "ProductSchema"))),
        ("JSON_POINTER_GET", ("CLOSED_UNION", "JSON_NULL", "JSON_BOOLEAN", "JSON_INTEGER", "JSON_BINARY64", "JSON_STRING", "JSON_ARRAY", "JSON_OBJECT", "VALIDATED_EXTERNAL_ATTESTATION"), "EXPECTED_TYPE"),
    ),
)
def test_second_red_named_structured_type_regressions(
    primitive_id: str, expected_input: object, expected_output: object,
) -> None:
    _, registry = _modules()
    contract = registry.get_primitive_contract(primitive_id)
    assert len(contract.ordered_input_contracts[0].accepted_types) == 1
    assert _observed_type_projection(contract.ordered_input_contracts[0].accepted_types[0]) == expected_input
    assert _observed_type_projection(contract.output_contract.output_type) == expected_output


def test_second_red_variadic_is_not_a_type_constructor() -> None:
    domain, _ = _modules()
    assert "VARIADIC" not in domain.TypeConstructor.__members__
    variadic = registry = _modules()[1].get_primitive_contract("EXPAND_EXPECTED_CROSS_PRODUCT").ordered_input_contracts[0]
    assert variadic.variadic is True


def test_second_red_specialization_inventory_is_exact_and_closed() -> None:
    domain, _ = _modules()
    inventory = set(_transcription_authority()["specialization_inventory"])
    assert set(domain._CLOSED_SPECIALIZATIONS) == inventory
    for unknown in ("", "UNKNOWN", "ROW<P>", "S,K"):
        with pytest.raises((TypeError, ValueError)):
            domain.ExecutionTypeReference(domain.TypeConstructor.EXACT, domain.ExecutionValueKind.TABLE, (), None, unknown)


def test_second_red_generic_metadata_is_a_validated_closed_carrier() -> None:
    domain, _ = _modules()
    assert tuple(field.name for field in fields(domain.GenericMetadata)) == (
        "raw_entry", *_transcription_authority()["generic_metadata_model"]["fields"]
    )
    with pytest.raises((TypeError, ValueError)):
        domain.GenericMetadata("", domain.GenericMetadataKind.TYPE_VARIABLE_BINDING, ("S",), domain.GenericMetadataRelation.BOUND_FROM_INPUT_SCHEMA, "ordered_input_contracts[0]")
    with pytest.raises((TypeError, ValueError)):
        domain.GenericMetadata("S=INPUT_SCHEMA", domain.GenericMetadataKind.TYPE_VARIABLE_BINDING, ("ARBITRARY",), domain.GenericMetadataRelation.BOUND_FROM_INPUT_SCHEMA, "ordered_input_contracts[0]")
    with pytest.raises((TypeError, ValueError)):
        domain.GenericMetadata("S=INPUT_SCHEMA", domain.GenericMetadataKind.TYPE_VARIABLE_BINDING, ("S",), domain.GenericMetadataRelation.EXACT_SAME_MEMBER_KIND, {"mutable": "target"})


@pytest.mark.parametrize("case", ("undeclared", "duplicate", "unused", "unresolved_output", "illegal_output_only", "wrong_relation", "wrong_target", "wrong_class"))
def test_second_red_fresh_baseline_generic_semantic_validation(case: str) -> None:
    domain, registry = _modules()
    semantic_validator = getattr(registry, "_validate_registry_semantics")
    malformed = _third_red_build_registry_validation_fixture(domain, registry, case)
    with pytest.raises(RuntimeError):
        semantic_validator(malformed)


def _assert_projection_is_deeply_immutable(value: object) -> None:
    assert type(value) in (tuple, str, int, bool, type(None))
    if type(value) is tuple:
        for item in value:
            _assert_projection_is_deeply_immutable(item)


def test_second_red_canonical_projection_is_complete_and_deeply_immutable() -> None:
    _, registry = _modules()
    expected_fields = tuple(_transcription_authority()["canonical_projection_contract"]["fields"])
    for contract in registry.get_primitive_contracts():
        projection = registry._canonical_contract_projection(contract)
        _assert_projection_is_deeply_immutable(projection)
        assert tuple(item[0] for item in projection) == expected_fields
        parameter_projection = dict(projection)["ordered_parameters"]
        assert all("literal_execution_kind" in dict(item) for item in parameter_projection)


def test_second_red_validator_is_semantic_not_baseline_self_comparison() -> None:
    source = inspect.getsource(_modules()[1]._validate_registry)
    assert "_CANONICAL_CONTRACTS" not in source
    assert "contracts != canonical" not in source
    assert callable(getattr(_modules()[1], "_validate_registry_semantics"))


@pytest.mark.parametrize(
    "field,replacement",
    (
        ("authority_kind", "MDE_UNKNOWN"),
        ("authority_identity", "sha256:" + "0" * 64),
        ("authority_version_field", "wrong_version"),
        ("authority_version", 999),
        ("selector_kind", "JSON_POINTER"),
        ("selector_value", "/wrong"),
    ),
)
def test_second_red_authority_symbol_requires_complete_reference(field: str, replacement: object) -> None:
    domain, registry = _modules()
    reference = registry._resolve_authority_reference("SEMANTIC_CORE")
    if field == "selector_kind":
        replacement = domain.AuthoritySelectorKind(replacement)
    with pytest.raises((KeyError, ValueError)):
        mutated = replace(reference, **{field: replacement})
        _ = mutated.symbol


@pytest.mark.parametrize("pointer", ("/", "/foo", "/foo/bar", "/a~1b", "/m~0n", "/normalized_record_equality_contract"))
def test_second_red_rfc6901_valid_pointers(pointer: str) -> None:
    domain, _ = _modules()
    reference = domain.NormativeAuthorityReference(
        "KIND", "sha256:" + "a" * 64, "contract_version", 1,
        domain.AuthoritySelectorKind.JSON_POINTER, pointer,
    )
    assert reference.selector_value == pointer


@pytest.mark.parametrize("pointer", ("foo", "/~2", "/~x", "/trailing~"))
def test_second_red_rfc6901_invalid_pointers(pointer: str) -> None:
    domain, _ = _modules()
    with pytest.raises((TypeError, ValueError)):
        domain.NormativeAuthorityReference(
            "KIND", "sha256:" + "a" * 64, "contract_version", 1,
            domain.AuthoritySelectorKind.JSON_POINTER, pointer,
        )


def test_second_red_complete_transcription_coverage_counts() -> None:
    _, registry = _modules()
    contracts = registry.get_primitive_contracts()
    parameters = [parameter for contract in contracts for parameter in contract.ordered_parameters]
    generics = [entry for contract in contracts for entry in contract.generic_metadata]
    authority_symbols = {
        reference.symbol for contract in contracts for reference in contract.normative_authorities
    } | {
        parameter.authority_reference.symbol for parameter in parameters
        if parameter.authority_reference is not None
    }
    assert (len(contracts), len(parameters), len(generics), len({entry.raw_entry for entry in generics}), len(authority_symbols)) == (33, 36, 30, 23, 15)


# Third-remediation RED: prove semantic validation remains independent of the
# static structures used to construct the canonical registry.


def _third_red_candidate_with_contract(registry: object, replacement: object) -> tuple[object, ...]:
    return tuple(
        replacement if item.primitive_id is replacement.primitive_id else item
        for item in registry.get_primitive_contracts()
    )


def _third_red_unsafe_contract_copy(contract: object, **changes: object) -> object:
    result = object.__new__(type(contract))
    for field in fields(contract):
        object.__setattr__(result, field.name, changes.get(field.name, getattr(contract, field.name)))
    return result


def _third_red_unsafe_frozen_dataclass_copy(instance: object, **changes: object) -> object:
    """Fabricate an impossible carrier solely for validator defense-in-depth tests."""
    result = object.__new__(type(instance))
    for field in fields(instance):
        object.__setattr__(result, field.name, changes.get(field.name, getattr(instance, field.name)))
    return result


def _third_red_build_registry_validation_fixture(
    domain: object, registry: object, case: str,
) -> tuple[object, ...]:
    """Build malformed candidates in tests without a production fixture API."""
    contracts = tuple(registry.get_primitive_contracts())
    contract = registry.get_primitive_contract("COMPARE_SCALAR")
    metadata = list(contract.generic_metadata)
    if case == "undeclared":
        unknown = domain.ExecutionTypeReference(domain.TypeConstructor.GENERIC, None, (), "P", None)
        inputs = (domain.PrimitiveInputContract(1, (unknown,), False, 1, 1),)
        contract = replace(contract, ordered_input_contracts=inputs)
    elif case == "duplicate":
        contract = replace(contract, generic_metadata=tuple(metadata + metadata))
    elif case == "wrong_class":
        contract = _third_red_unsafe_contract_copy(contract, generic_metadata=(object(),))
    else:
        changes: dict[str, object] = {}
        if case == "unused":
            changes["subjects"] = ("P",)
        elif case == "unresolved_output":
            changes["target"] = "missing"
        elif case == "illegal_output_only":
            changes["subjects"] = ("J",)
        elif case == "wrong_relation":
            changes["relation"] = domain.GenericMetadataRelation.EXACT_SAME_MEMBER_KIND
        elif case == "wrong_target":
            changes["target"] = "ordered_input_contracts[99]"
        else:
            raise KeyError(case)
        metadata[0] = _third_red_unsafe_frozen_dataclass_copy(metadata[0], **changes)
        contract = replace(contract, generic_metadata=tuple(metadata))
    return tuple(
        contract if item.primitive_id is contract.primitive_id else item
        for item in contracts
    )


@pytest.mark.parametrize(
    "field,replacement_name",
    (
        ("ordinal", "ordinal"),
        ("name", "name"),
        ("configuration_kind", "configuration_kind"),
        ("required", "required"),
        ("nullable", "nullable"),
        ("minimum_cardinality", "minimum_cardinality"),
        ("maximum_cardinality", "maximum_cardinality"),
        ("unique_members", "unique_members"),
        ("order_significant", "order_significant"),
        ("allowed_literals", "allowed_literals"),
        ("literal_execution_kind", "literal_execution_kind"),
        ("authority_reference", "authority_reference"),
        ("binding_rule", "binding_rule"),
        ("cross_parameter_constraints", "cross_parameter_constraints"),
    ),
)
def test_third_red_complete_parameter_semantics_are_validated(
    field: str, replacement_name: str,
) -> None:
    domain, registry = _modules()
    contract = registry.get_primitive_contract("BOOLEAN_ALL")
    parameter = contract.ordered_parameters[0]
    replacements = {
        "ordinal": 2,
        "name": "wrong_minimum_inputs",
        "configuration_kind": domain.ConfigurationValueKind.ENUM_LITERAL,
        "required": False,
        "nullable": True,
        "minimum_cardinality": 0,
        "maximum_cardinality": 1,
        "unique_members": False,
        "order_significant": True,
        "allowed_literals": (0,),
        "literal_execution_kind": domain.ExecutionTypeReference(
            domain.TypeConstructor.EXACT, domain.ExecutionValueKind.BOOLEAN, (), None, None
        ),
        "authority_reference": registry._resolve_authority_reference("FAMILY_MAPPING_AUTHORITY"),
        "binding_rule": domain.ParameterBindingRule.EXACT_BOOLEAN,
        "cross_parameter_constraints": (domain.CrossParameterConstraint.EXPECTED_TYPE_BINDS_OUTPUT_KIND,),
    }
    mutated_parameter = replace(parameter, **{field: replacements[replacement_name]})
    mutated_contract = _third_red_unsafe_contract_copy(
        contract, ordered_parameters=(mutated_parameter,)
    )
    candidate = _third_red_candidate_with_contract(registry, mutated_contract)
    with pytest.raises(RuntimeError):
        registry._validate_registry(candidate)


@pytest.mark.parametrize(
    "case",
    (
        "ordinal", "accepted_types", "variadic", "minimum_arity", "maximum_arity",
        "reordered_union", "missing_union_member", "wrong_nested_type",
        "wrong_specialization", "wrong_generic_symbol",
    ),
)
def test_third_red_input_contract_and_arity_semantics_are_validated(case: str) -> None:
    domain, registry = _modules()
    contract = registry.get_primitive_contract(
        "EXPAND_EXPECTED_CROSS_PRODUCT"
        if case in {"minimum_arity", "maximum_arity"}
        else "JSON_POINTER_GET"
    )
    input_contract = contract.ordered_input_contracts[0]
    union_type = input_contract.accepted_types[0]
    boolean_type = domain.ExecutionTypeReference(
        domain.TypeConstructor.EXACT, domain.ExecutionValueKind.BOOLEAN, (), None, None
    )
    if case == "ordinal":
        mutated_input = replace(input_contract, ordinal=2)
    elif case == "accepted_types":
        mutated_input = replace(input_contract, accepted_types=(boolean_type,))
    elif case == "variadic":
        mutated_input = replace(input_contract, variadic=True, minimum_arity=0, maximum_arity=None)
    elif case == "minimum_arity":
        mutated_input = replace(input_contract, minimum_arity=1)
    elif case == "maximum_arity":
        mutated_input = replace(input_contract, maximum_arity=2)
    elif case == "reordered_union":
        mutated_union = replace(union_type, arguments=tuple(reversed(union_type.arguments)))
        mutated_input = replace(input_contract, accepted_types=(mutated_union,))
    elif case == "missing_union_member":
        mutated_union = replace(union_type, arguments=union_type.arguments[:-1])
        mutated_input = replace(input_contract, accepted_types=(mutated_union,))
    elif case == "wrong_nested_type":
        mutated_union = replace(union_type, arguments=(*union_type.arguments[:-1], boolean_type))
        mutated_input = replace(input_contract, accepted_types=(mutated_union,))
    elif case == "wrong_specialization":
        specialized = domain.ExecutionTypeReference(
            domain.TypeConstructor.EXACT, domain.ExecutionValueKind.JSON_OBJECT,
            (), None, "MarkdownTemplateCatalogSchema",
        )
        mutated_input = replace(input_contract, accepted_types=(specialized,))
    else:
        generic = domain.ExecutionTypeReference(domain.TypeConstructor.GENERIC, None, (), "S", None)
        mutated_input = replace(input_contract, accepted_types=(generic,))
    mutated_contract = _third_red_unsafe_contract_copy(
        contract, ordered_input_contracts=(mutated_input,)
    )
    candidate = _third_red_candidate_with_contract(registry, mutated_contract)
    with pytest.raises(RuntimeError):
        registry._validate_registry(candidate)


@pytest.mark.parametrize("source_family", ("parameter", "structured_type", "generic_metadata"))
def test_third_red_corrupted_construction_source_cannot_define_semantic_truth(
    source_family: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    domain, registry = _modules()
    if source_family == "parameter":
        corrupted = dict(registry._PARAMETER_METADATA)
        row = list(corrupted[("BOOLEAN_ALL", 1)])
        row[2] = "BOOLEAN"
        corrupted[("BOOLEAN_ALL", 1)] = tuple(row)
        monkeypatch.setattr(registry, "_PARAMETER_METADATA", corrupted)
        primitive_id = "BOOLEAN_ALL"
    elif source_family == "structured_type":
        corrupted = dict(registry._TYPE_OVERRIDES)
        corrupted["COMPARE_SCALAR"] = (
            registry._input(1, registry._type(domain.ExecutionValueKind.BOOLEAN)),
        )
        monkeypatch.setattr(registry, "_TYPE_OVERRIDES", corrupted)
        primitive_id = "COMPARE_SCALAR"
    else:
        corrupted = dict(registry._GENERIC_METADATA)
        corrupted["COMPARE_SCALAR"] = (
            *corrupted["COMPARE_SCALAR"], *corrupted["COMPARE_SCALAR"],
        )
        monkeypatch.setattr(registry, "_GENERIC_METADATA", corrupted)
        primitive_id = "COMPARE_SCALAR"
    spec = next(item for item in registry._SPECS if item[0] == primitive_id)
    malformed = registry._make_contract(spec)
    candidate = _third_red_candidate_with_contract(registry, malformed)
    with pytest.raises(RuntimeError):
        registry._validate_registry(candidate)


@pytest.mark.parametrize(
    "case",
    (
        "duplicate", "unused", "illegal_output_only", "wrong_class",
        "wrong_subject", "wrong_target", "wrong_raw_class",
    ),
)
def test_third_red_generic_rules_survive_coupled_source_corruption(
    case: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    domain, registry = _modules()
    contract = registry.get_primitive_contract("COMPARE_SCALAR")
    entry = contract.generic_metadata[0]
    if case == "duplicate":
        metadata = (entry, entry)
    else:
        changes = {
            "unused": {"subjects": ("P",)},
            "illegal_output_only": {"subjects": ("J",)},
            "wrong_class": {"kind": domain.GenericMetadataKind.ARITY_CONSTRAINT},
            "wrong_subject": {"subjects": ("E",)},
            "wrong_target": {"target": "ordered_input_contracts[99]"},
            "wrong_raw_class": {
                "raw_entry": "S=INPUT_SCHEMA",
                "kind": domain.GenericMetadataKind.ARITY_CONSTRAINT,
                "relation": domain.GenericMetadataRelation.BOUND_FROM_INPUT_SCHEMA,
                "target": "ordered_input_contracts[0]",
            },
        }[case]
        metadata = (_third_red_unsafe_frozen_dataclass_copy(entry, **changes),)
    corrupted = dict(registry._GENERIC_METADATA)
    corrupted["COMPARE_SCALAR"] = metadata
    monkeypatch.setattr(registry, "_GENERIC_METADATA", corrupted)
    malformed = replace(contract, generic_metadata=metadata)
    candidate = _third_red_candidate_with_contract(registry, malformed)
    with pytest.raises(RuntimeError):
        registry._validate_registry(candidate)


@pytest.mark.parametrize(
    "case,kind,subjects,target",
    (
        ("wrong_kind", "ARITY_CONSTRAINT", ("S",), "ordered_input_contracts[0]"),
        ("wrong_subject", "TYPE_VARIABLE_BINDING", ("E",), "ordered_input_contracts[0]"),
        ("wrong_subject_cardinality", "TYPE_VARIABLE_BINDING", ("S", "E"), "ordered_input_contracts[0]"),
        ("wrong_target_shape", "TYPE_VARIABLE_BINDING", ("S",), ("ordered_input_contracts[0]",)),
        ("wrong_target_value", "TYPE_VARIABLE_BINDING", ("S",), "nonsense"),
        ("wrong_valid_class_relation_pair", "FIELD_TYPE_CONSTRAINT", ("S",), "ordered_input_contracts[0]"),
    ),
)
def test_third_red_generic_metadata_constructor_closes_complete_combination(
    case: str, kind: str, subjects: tuple[str, ...], target: object,
) -> None:
    domain, _ = _modules()
    with pytest.raises((TypeError, ValueError)):
        domain.GenericMetadata(
            "S=INPUT_SCHEMA", domain.GenericMetadataKind(kind), subjects,
            domain.GenericMetadataRelation.BOUND_FROM_INPUT_SCHEMA, target,
        )


# Fourth-remediation RED: initial/shared construction sources must not become
# validation authority merely because the validator snapshots the same source.


@pytest.mark.parametrize(
    "field_index,replacement",
    (
        (1, "INTEGER"),
        (5, "NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS"),
        (7, ("INPUT_TYPE_FAILURE",)),
        (12, ("CORRUPTED_INVARIANT",)),
    ),
)
def test_fourth_red_shared_specs_cannot_define_initial_validation_truth(
    field_index: int, replacement: object, monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, registry = _modules()
    specs = list(registry._SPECS)
    row = list(specs[0])
    row[field_index] = replacement
    specs[0] = tuple(row)
    monkeypatch.setattr(registry, "_SPECS", tuple(specs))
    candidate = tuple(registry._make_contract(spec) for spec in registry._SPECS)
    with pytest.raises(RuntimeError):
        registry._validate_registry(candidate)


@pytest.mark.parametrize("dimension,index,replacement", (
    ("literal_execution_kind", 2, "BOOLEAN"),
    ("nullable", 4, True),
))
def test_fourth_red_pre_snapshot_parameter_corruption_is_rejected(
    dimension: str, index: int, replacement: object, monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, registry = _modules()
    metadata = dict(registry._PARAMETER_METADATA)
    row = list(metadata[("BOOLEAN_ALL", 1)])
    row[index] = replacement
    metadata[("BOOLEAN_ALL", 1)] = tuple(row)
    monkeypatch.setattr(registry, "_PARAMETER_METADATA", metadata)
    monkeypatch.setattr(registry, "_PARAMETER_VALIDATION_RULES", tuple(metadata.items()), raising=False)
    spec = next(item for item in registry._SPECS if item[0] == "BOOLEAN_ALL")
    malformed = registry._make_contract(spec)
    candidate = _third_red_candidate_with_contract(registry, malformed)
    with pytest.raises(RuntimeError):
        registry._validate_registry(candidate)


@pytest.mark.parametrize("boundary", ("input", "output"))
def test_fourth_red_pre_snapshot_type_corruption_is_rejected(
    boundary: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    domain, registry = _modules()
    if boundary == "input":
        source = dict(registry._TYPE_OVERRIDES)
        source["COMPARE_SCALAR"] = (registry._input(1, registry._type(domain.ExecutionValueKind.BOOLEAN)),)
        monkeypatch.setattr(registry, "_TYPE_OVERRIDES", source)
        monkeypatch.setattr(registry, "_INPUT_VALIDATION_RULES", tuple(source.items()), raising=False)
        primitive_id = "COMPARE_SCALAR"
    else:
        source = dict(registry._OUTPUT_OVERRIDES)
        source["GROUP_TABLE"] = registry._type(domain.ExecutionValueKind.BOOLEAN)
        monkeypatch.setattr(registry, "_OUTPUT_OVERRIDES", source)
        monkeypatch.setattr(registry, "_OUTPUT_VALIDATION_RULES", tuple(source.items()), raising=False)
        primitive_id = "GROUP_TABLE"
    spec = next(item for item in registry._SPECS if item[0] == primitive_id)
    malformed = registry._make_contract(spec)
    candidate = _third_red_candidate_with_contract(registry, malformed)
    with pytest.raises(RuntimeError):
        registry._validate_registry(candidate)


def test_fourth_red_initial_duplicate_generic_source_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, registry = _modules()
    source = dict(registry._GENERIC_METADATA)
    source["COMPARE_SCALAR"] = source["COMPARE_SCALAR"] * 2
    monkeypatch.setattr(registry, "_GENERIC_METADATA", source)
    monkeypatch.setattr(registry, "_GENERIC_VALIDATION_RULES", tuple(source.items()), raising=False)
    spec = next(item for item in registry._SPECS if item[0] == "COMPARE_SCALAR")
    malformed = registry._make_contract(spec)
    candidate = _third_red_candidate_with_contract(registry, malformed)
    with pytest.raises(RuntimeError):
        registry._validate_registry(candidate)


def test_fourth_red_static_source_coupling_is_prohibited() -> None:
    tree = ast.parse(REGISTRY_PATH.read_text(encoding="utf-8"))
    prohibited_sources = {
        "_PARAMETER_METADATA", "_GENERIC_METADATA", "_TYPE_OVERRIDES", "_OUTPUT_OVERRIDES",
    }
    coupled = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        target = node.targets[0]
        value = node.value
        if not isinstance(target, ast.Name) or "VALIDATION_RULES" not in target.id:
            continue
        for child in ast.walk(value):
            if isinstance(child, ast.Name) and child.id in prohibited_sources:
                coupled.add((target.id, child.id))
    validator = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_validate_registry_semantics"
    )
    validator_names = {node.id for node in ast.walk(validator) if isinstance(node, ast.Name)}
    assert not coupled
    assert "_SPECS" not in validator_names

def test_load_validated_manifest_tree_contract_is_exact() -> None:
    domain, registry = _modules()
    contract = registry.get_primitive_contract(
        "LOAD_VALIDATED_MANIFEST_TREE"
    )

    assert contract.primitive_id is (
        domain.PrimitiveId.LOAD_VALIDATED_MANIFEST_TREE
    )
    assert contract.contract_version == 1
    assert contract.semantic_family.value == "LOAD"
    assert contract.ordered_parameters == ()
    assert contract.generic_metadata == ()

    assert len(contract.ordered_input_contracts) == 1
    input_contract = contract.ordered_input_contracts[0]
    assert input_contract.ordinal == 1
    assert input_contract.variadic is False
    assert tuple(
        value.canonical_expression
        for value in input_contract.accepted_types
    ) == ("VALIDATED_FUTURE_PACKAGE_OBSERVATION",)

    assert (
        contract.output_contract.output_type.canonical_expression
        == "VALIDATED_MANIFEST_TREE"
    )
    assert contract.output_contract.schema_rule.value == (
        "A1_S21_MANIFEST_CONTRACT_AUTHORITY"
    )
    assert contract.determinism.value == (
        "DETERMINISTIC_WITH_AUTHORITY_QUALIFIED_EVIDENCE"
    )
    assert contract.evidence_requirement.value == (
        "AUTHORITY_QUALIFIED_INPUT"
    )
    assert tuple(
        failure.value for failure in contract.allowed_failures
    ) == (
        "CONTRACT_UNAVAILABLE",
        "INPUT_TYPE_FAILURE",
        "CARDINALITY_FAILURE",
        "VALUE_FAILURE",
        "CONFLICT_FAILURE",
        "UNSUPPORTED_EVIDENCE",
        "RESOURCE_LIMIT_FAILURE",
    )
    assert contract.ordering_semantics.value == (
        "A1_S21_EXACT_MANIFEST_ARTIFACT_ORDER"
    )
    assert contract.resource_policy_binding.value == (
        "LOAD_VALIDATED_MANIFEST_TREE"
    )
    assert tuple(
        reference.symbol
        for reference in contract.normative_authorities
    ) == (
        "LEDGER_BINDING",
        "A1_S21_MANIFEST_CONTRACT_AUTHORITY",
        "RESOURCE_POLICY",
    )
    assert contract.historical_parameter_supersession.value == (
        "BINDING_AUTHORITY"
    )
    assert contract.invariants == (
        "EXACT_VALIDATED_FUTURE_PACKAGE_INPUT",
        "EXACT_MANIFEST_MEMBER_ONLY",
        "NO_FILESYSTEM",
        "NO_PUBLICATION_CORE",
        "NO_NORMALIZATION",
        "NO_REPAIR",
        "NO_HIDDEN_COERCION",
        "CANONICAL_JSON_REQUIRED",
        "EXACT_DOCUMENT_KEY_INVENTORY",
        "EXACT_SCHEMA_VERSION",
        "RUN_ID_EQUALS_SCIENTIFIC_RUN_IDENTITY",
        "EXACT_ORDERED_ARTIFACTS",
        "EXACT_ARTIFACT_OBJECT_MEMBERSHIP",
        "EXACT_ARTIFACT_VALUE_KEYS",
        "MANIFEST_SELF_EXCLUDED",
        "NO_PACKAGE_TREE_COMPARISON",
    )


# A7 future-package JSON-member loader RED boundary.


def test_future_package_json_member_loader_primitive_id_exists() -> None:
    from src.research.temporal_stability.primitive_contract_domain import (
        PrimitiveId,
    )

    assert hasattr(
        PrimitiveId,
        "LOAD_VALIDATED_FUTURE_PACKAGE_JSON_MEMBER",
    )


def test_future_package_json_member_loader_contract_is_exact() -> None:
    from src.research.temporal_stability.primitive_contract_domain import (
        ExecutionValueKind,
        PrimitiveId,
        TypeConstructor,
    )
    from src.research.temporal_stability.primitive_contract_registry import (
        get_primitive_contract,
    )

    primitive_id = PrimitiveId.LOAD_VALIDATED_FUTURE_PACKAGE_JSON_MEMBER
    contract = get_primitive_contract(primitive_id)

    assert contract.primitive_id is primitive_id

    assert len(contract.ordered_input_contracts) == 1
    input_contract = contract.ordered_input_contracts[0]

    assert input_contract.ordinal == 1
    assert input_contract.variadic is False
    assert input_contract.minimum_arity == 1
    assert input_contract.maximum_arity == 1
    assert len(input_contract.accepted_types) == 1

    accepted = input_contract.accepted_types[0]

    assert accepted.constructor is TypeConstructor.EXACT
    assert (
        accepted.execution_kind
        is ExecutionValueKind.VALIDATED_FUTURE_PACKAGE_OBSERVATION
    )
    assert accepted.arguments == ()
    assert accepted.generic_symbol is None
    assert accepted.specialization is None

    output = contract.output_contract.output_type

    assert output.constructor is TypeConstructor.EXACT
    assert output.execution_kind is ExecutionValueKind.JSON_OBJECT


def test_load_json_typed_remains_physical_json_only() -> None:
    from src.research.temporal_stability.primitive_contract_domain import (
        ExecutionValueKind,
        TypeConstructor,
    )
    from src.research.temporal_stability.primitive_contract_registry import (
        get_primitive_contract,
    )

    contract = get_primitive_contract("LOAD_JSON_TYPED")

    assert len(contract.ordered_input_contracts) == 1
    accepted_types = contract.ordered_input_contracts[0].accepted_types

    assert len(accepted_types) == 1

    accepted = accepted_types[0]

    assert accepted.constructor is TypeConstructor.EXACT
    assert (
        accepted.execution_kind
        is ExecutionValueKind.VALIDATED_PHYSICAL_DATASET
    )
    assert accepted.specialization == "JSON"
