from __future__ import annotations

from dataclasses import FrozenInstanceError, replace

import pytest

from src.research.temporal_stability import source_contract_domain as domain
from src.research.temporal_stability import source_contract_registry as registry
from src.research.temporal_stability.source_contract_domain import (
    LogicalViewContract,
    SourceCategory,
    SourceContract,
)
from src.research.temporal_stability.source_contract_registry import (
    LOGICAL_VIEW_CONTRACTS,
    MANIFEST_ROLES,
    SOURCE_CONTRACTS,
)


EXPECTED_CONTRACT_IDS = tuple(f"S{ordinal:02d}" for ordinal in range(1, 22))
EXPECTED_LOGICAL_VIEW_IDS = (
    "VALIDATED_COHORT_VIEW",
    "TEMPORAL_COHORT_LINEAGE_VIEW",
    "TEMPORAL_COHORT_PARENT_EDGE_VIEW",
)
EXPECTED_PHYSICAL_SCHEMA_IDS = {
    "S02",
    "S03",
    "S04",
    "S06",
    "S10",
    "S11",
    "S13",
    "S16",
    "S18",
}
FORBIDDEN_PLACEHOLDERS = (
    "MISSING_REQUIRED_DECISION",
    "TODO",
    "UNKNOWN",
    "UNDEFINED",
)


def test_registry_contains_exactly_21_contracts() -> None:
    assert len(SOURCE_CONTRACTS) == 21
    assert all(isinstance(contract, SourceContract) for contract in SOURCE_CONTRACTS)


def test_registry_contract_ids_are_exact_complete_and_ordered() -> None:
    observed = tuple(contract.contract_id for contract in SOURCE_CONTRACTS)

    assert observed == EXPECTED_CONTRACT_IDS
    assert len(set(observed)) == len(observed)


def test_registry_contains_only_the_three_frozen_logical_views() -> None:
    assert all(
        isinstance(view, LogicalViewContract) for view in LOGICAL_VIEW_CONTRACTS
    )
    assert tuple(view.view_id for view in LOGICAL_VIEW_CONTRACTS) == (
        EXPECTED_LOGICAL_VIEW_IDS
    )


def test_source_category_domain_is_closed() -> None:
    assert tuple(category.value for category in SourceCategory) == (
        "PHYSICAL_IMMUTABLE_INPUT",
        "DERIVED_STUDY_OUTPUT",
        "CONTRACT_DOCUMENT",
        "RAW_BYTE_OUTPUT",
        "RUNTIME_OBSERVATION",
        "EXTERNAL_EVIDENCE",
    )


def test_registry_contains_no_unresolved_placeholder() -> None:
    registry_text = repr((SOURCE_CONTRACTS, LOGICAL_VIEW_CONTRACTS))

    assert all(token not in registry_text for token in FORBIDDEN_PLACEHOLDERS)


def test_manifest_roles_are_distinct_and_noninterchangeable() -> None:
    current = MANIFEST_ROLES["current_preregistration_package"]
    future = MANIFEST_ROLES["future_temporal_result_package"]

    assert current.filename == "research_manifest.json"
    assert future.filename == "manifest.json"
    assert current.filename != future.filename
    assert current.package_scope != future.package_scope
    assert current.interchangeable is False
    assert future.interchangeable is False


def test_s15_is_external_evidence_outside_all_child_identities() -> None:
    s15 = next(
        contract for contract in SOURCE_CONTRACTS if contract.contract_id == "S15"
    )

    assert s15.category is SourceCategory.EXTERNAL_EVIDENCE
    assert s15.in_scientific_identity is False
    assert s15.in_run_identity is False
    assert s15.in_child_package_identity is False


@pytest.mark.parametrize(
    "collection",
    (SOURCE_CONTRACTS, LOGICAL_VIEW_CONTRACTS),
)
def test_registry_collections_are_immutable_tuples(collection: object) -> None:
    assert isinstance(collection, tuple)


def test_source_contracts_are_immutable() -> None:
    with pytest.raises(FrozenInstanceError):
        SOURCE_CONTRACTS[0].contract_id = "S99"  # type: ignore[misc]


def test_logical_view_contracts_are_immutable() -> None:
    with pytest.raises(FrozenInstanceError):
        LOGICAL_VIEW_CONTRACTS[0].view_id = "OTHER"  # type: ignore[misc]


def test_registry_has_unique_contract_and_view_names() -> None:
    contract_names = tuple(contract.canonical_name for contract in SOURCE_CONTRACTS)
    view_names = tuple(view.canonical_name for view in LOGICAL_VIEW_CONTRACTS)

    assert len(set(contract_names)) == len(contract_names)
    assert len(set(view_names)) == len(view_names)
    assert set(contract_names).isdisjoint(view_names)


def test_authority_binding_separates_contract_and_source_schema_versions() -> None:
    for contract in SOURCE_CONTRACTS:
        assert contract.authority.a1_contract_version == 1
        assert not hasattr(contract.authority, "schema_version")

    assert {
        contract.authority.source_schema_version
        for contract in SOURCE_CONTRACTS
        if contract.physical_schema is not None
    }


def test_registry_binds_exactly_the_frozen_physical_schema_inventory() -> None:
    observed = {
        contract.contract_id
        for contract in SOURCE_CONTRACTS
        if contract.physical_schema is not None
    }

    assert observed == EXPECTED_PHYSICAL_SCHEMA_IDS


def test_runtime_and_external_evidence_contracts_have_no_physical_schema() -> None:
    for source_id in ("S08", "S09", "S15", "S21"):
        assert next(
            contract
            for contract in SOURCE_CONTRACTS
            if contract.contract_id == source_id
        ).physical_schema is None


def test_physical_schema_contracts_are_complete_and_immutable() -> None:
    physical_contracts = tuple(
        contract
        for contract in SOURCE_CONTRACTS
        if contract.physical_schema is not None
    )

    for contract in physical_contracts:
        schema = contract.physical_schema
        assert schema is not None
        assert schema.format in {"CSV", "JSON"}
        assert schema.fields
        assert tuple(field.ordinal for field in schema.fields) == tuple(
            range(1, len(schema.fields) + 1)
        )
        assert len({field.name for field in schema.fields}) == len(schema.fields)
        assert schema.dataset.grain
        assert schema.dataset.key
        assert schema.dataset.ordering
        assert schema.dataset.duplicate_policy
        assert schema.dataset.missing_policy
        assert schema.dataset.extra_policy
        assert schema.serialization.encoding == "UTF-8"
        assert schema.serialization.bom_policy == "PROHIBITED"
        assert schema.serialization.newline_policy == "LF"
        assert isinstance(schema.serialization.final_newline, bool)

        with pytest.raises(FrozenInstanceError):
            schema.format = "OTHER"  # type: ignore[misc]


def test_field_contracts_expose_closed_physical_constraints() -> None:
    for contract in SOURCE_CONTRACTS:
        if contract.physical_schema is None:
            continue
        for field in contract.physical_schema.fields:
            assert field.ordinal >= 1
            assert field.name
            assert field.physical_type
            assert field.scalar_domain
            assert field.lexical_grammar
            assert isinstance(field.nullable, bool)
            assert field.finite_policy
            assert isinstance(field.enum_values, tuple)
            assert field.range_constraint is None or field.range_constraint


def _logical_view(view_id: str) -> LogicalViewContract:
    return next(
        view for view in LOGICAL_VIEW_CONTRACTS if view.view_id == view_id
    )


def _enum_value(value: object) -> object:
    return getattr(value, "value", value)


def _assert_no_mutable_container(value: object) -> None:
    assert not isinstance(value, (dict, list, set))
    if isinstance(value, tuple):
        for item in value:
            _assert_no_mutable_container(item)
    elif hasattr(value, "__dataclass_fields__"):
        for name in value.__dataclass_fields__:  # type: ignore[attr-defined]
            _assert_no_mutable_container(getattr(value, name))


def test_logical_views_expose_distinct_executable_contract_versions() -> None:
    assert tuple(
        view.view_contract_version for view in LOGICAL_VIEW_CONTRACTS
    ) == (1, 1, 1)
    assert all(
        view.view_contract_version
        == view.view_contract_version
        for view in LOGICAL_VIEW_CONTRACTS
    )
    assert all(
        not hasattr(view, "source_schema_version")
        for view in LOGICAL_VIEW_CONTRACTS
    )


def test_logical_view_operation_mapping_is_closed_and_exact() -> None:
    assert tuple(
        _enum_value(view.operation) for view in LOGICAL_VIEW_CONTRACTS
    ) == ("FILTER", "INNER_JOIN", "INNER_JOIN")


def test_validated_cohort_view_has_only_the_exact_boolean_filter() -> None:
    view = _logical_view("VALIDATED_COHORT_VIEW")
    filter_contract = view.filter_contract

    assert filter_contract.input_id == "S04"
    assert filter_contract.field == "is_significant"
    assert _enum_value(filter_contract.operator) == "EXACT_EQUAL"
    assert filter_contract.value is True
    assert view.join_contract is None
    assert all(
        prohibited not in repr(filter_contract)
        for prohibited in (
            "p_value",
            "adjusted_p_value",
            "fdr_rank",
            "effect_size",
            "stability",
            "pattern",
            "cluster",
        )
    )


def test_lineage_view_has_exact_candidate_inner_join_contract() -> None:
    view = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW")
    join = view.join_contract

    assert view.filter_contract is None
    assert join.left_input_id == "S02"
    assert join.right_input_id == "VALIDATED_COHORT_VIEW"
    assert join.left_field == "candidate"
    assert join.right_field == "candidate"
    assert _enum_value(join.join_kind) == "INNER"
    assert _enum_value(join.equality) == "EXACT_TYPED_EQUALITY"


def test_parent_edge_view_has_exact_child_side_inner_join_contract() -> None:
    view = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW")
    join = view.join_contract

    assert view.filter_contract is None
    assert join.left_input_id == "S10"
    assert join.right_input_id == "VALIDATED_COHORT_VIEW"
    assert join.left_field == "child_candidate"
    assert join.right_field == "candidate"
    assert _enum_value(join.join_kind) == "INNER"
    assert _enum_value(join.equality) == "EXACT_TYPED_EQUALITY"
    assert join.filter_right_side_only is True


def test_all_logical_views_preserve_every_left_source_field() -> None:
    assert all(
        _enum_value(view.output_policy) == "PRESERVE_ALL_LEFT_SOURCE_FIELDS"
        for view in LOGICAL_VIEW_CONTRACTS
    )


def test_logical_view_grains_and_keys_are_exact() -> None:
    cohort = _logical_view("VALIDATED_COHORT_VIEW")
    lineage = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW")
    parent = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW")

    assert cohort.grain == ("candidate",)
    assert cohort.logical_key == ("candidate",)
    assert lineage.grain == ("lineage_id",)
    assert lineage.logical_key == ("lineage_id",)
    assert parent.grain == ("child_candidate", "removed_property_name")
    assert parent.logical_key == ("child_candidate", "removed_property_name")
    assert "parent_candidate" not in parent.logical_key
    assert "removed_property_value" not in parent.logical_key


def test_logical_view_ordering_and_null_policies_are_complete() -> None:
    cohort = _logical_view("VALIDATED_COHORT_VIEW")
    lineage = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW")
    parent = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW")

    assert tuple(
        (term.field, _enum_value(term.direction), _enum_value(term.nulls))
        for term in cohort.ordering
    ) == (("candidate", "ASCENDING", "NOT_APPLICABLE"),)
    assert tuple(
        (term.field, _enum_value(term.direction), _enum_value(term.nulls))
        for term in lineage.ordering
    ) == (
        ("candidate", "ASCENDING", "NOT_APPLICABLE"),
        ("canonical_pattern", "ASCENDING", "NOT_APPLICABLE"),
        ("cluster_id", "ASCENDING", "FIRST"),
        ("membership_status", "ASCENDING", "NOT_APPLICABLE"),
        ("lineage_id", "ASCENDING", "NOT_APPLICABLE"),
    )
    assert tuple(term.field for term in parent.ordering) == (
        "child_candidate",
        "removed_property_name",
        "parent_candidate",
    )


def test_parent_edge_ordering_contains_frozen_family_ordinals() -> None:
    parent = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW")

    assert parent.ordering[1].ordinal_mapping == (
        ("breakout_strength_bucket", 1),
        ("parkinson_volatility_regime", 2),
        ("pdh_distance_bucket", 3),
        ("pdl_distance_bucket", 4),
        ("range_compression_regime", 5),
        ("session", 6),
        ("weekday", 7),
    )


def test_logical_view_cardinality_and_coverage_contracts_are_exact() -> None:
    cohort = _logical_view("VALIDATED_COHORT_VIEW").cardinality
    lineage = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").cardinality
    parent = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW").cardinality

    assert (cohort.source_record_count, cohort.record_count) == (1125, 374)
    assert (cohort.identity_count, cohort.per_identity_count) == (374, None)
    assert cohort.complete_coverage is True
    assert cohort.forbid_nonmember_output is True
    assert (lineage.source_record_count, lineage.record_count) == (6130, 2479)
    assert (lineage.identity_count, lineage.per_identity_count) == (374, None)
    assert lineage.complete_coverage is True
    assert lineage.forbid_nonmember_output is True
    assert (parent.source_record_count, parent.record_count) == (4500, 1496)
    assert (parent.identity_count, parent.per_identity_count) == (374, 4)
    assert parent.complete_coverage is True
    assert parent.forbid_nonmember_output is True


def test_logical_view_duplicate_and_conflict_policies_fail_closed() -> None:
    cohort = _logical_view("VALIDATED_COHORT_VIEW").duplicate_policy
    lineage = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").duplicate_policy
    parent = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW").duplicate_policy

    assert _enum_value(cohort.duplicate_key) == "REJECT"
    assert _enum_value(cohort.conflicting_row) == "REJECT"
    assert _enum_value(lineage.duplicate_key) == "REJECT"
    assert _enum_value(lineage.normalized_output_row) == "REJECT"
    assert _enum_value(lineage.conflicting_row) == "REJECT"
    assert _enum_value(parent.duplicate_key) == "REJECT"
    assert _enum_value(parent.conflicting_row) == "REJECT"


def test_logical_view_identity_contracts_are_machine_executable() -> None:
    expected_payloads = (
        "ORDERED_CANDIDATE_IDENTITIES",
        "ORDERED_COMPLETE_OUTPUT_ROWS",
        "ORDERED_COMPLETE_OUTPUT_ROWS",
    )
    for view, output_payload in zip(
        LOGICAL_VIEW_CONTRACTS,
        expected_payloads,
        strict=True,
    ):
        identity = view.identity_contract
        assert identity.algorithm == "sha256"
        assert identity.canonicalization == "RFC 8785"
        assert identity.encoding == "UTF-8"
        assert identity.include_view_id is True
        assert identity.include_view_contract_version is True
        assert identity.ordered_input_identities is True
        assert _enum_value(identity.output_payload) == output_payload
        assert identity.digest_representation == "sha256:<64-lowercase-hex>"


def test_logical_view_identities_exclude_operational_paths() -> None:
    assert all(
        view.identity_contract.exclude_operational_paths is True
        for view in LOGICAL_VIEW_CONTRACTS
    )


def test_logical_view_consumer_bindings_are_exact() -> None:
    assert _logical_view("VALIDATED_COHORT_VIEW").consumers == (
        "COHORT_DEPENDENT_LEDGERS",
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        "TEMPORAL_COHORT_PARENT_EDGE_VIEW",
    )
    assert _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").consumers == (
        "RECON_002",
        "RECON_007",
        "RECON_012",
        "RECON_036",
        "RECON_042",
        "RECON_050",
    )
    assert _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW").consumers == (
        "RECON_043",
        "RECON_048",
        "RECON_051",
    )


def test_nested_logical_view_metadata_is_deeply_immutable() -> None:
    for view in LOGICAL_VIEW_CONTRACTS:
        _assert_no_mutable_container(view)

    with pytest.raises(FrozenInstanceError):
        _logical_view("VALIDATED_COHORT_VIEW").cardinality.record_count = 0


def test_enriched_logical_view_registry_has_no_unresolved_placeholder() -> None:
    registry_text = repr(LOGICAL_VIEW_CONTRACTS)

    assert all(token not in registry_text for token in FORBIDDEN_PLACEHOLDERS)


def test_enriched_registry_still_contains_no_fourth_logical_view() -> None:
    assert tuple(view.view_id for view in LOGICAL_VIEW_CONTRACTS) == (
        EXPECTED_LOGICAL_VIEW_IDS
    )


def test_identity_preimage_has_exact_closed_top_level_and_input_schemas() -> None:
    expected_top_level = (
        "view_id",
        "view_contract_version",
        "input_identities",
        "output_payload",
    )
    expected_input_identity = (
        "input_id",
        "input_kind",
        "content_identity",
    )

    for view in LOGICAL_VIEW_CONTRACTS:
        identity = view.identity_contract
        assert identity.preimage_fields == expected_top_level
        assert identity.input_identity_fields == expected_input_identity
        assert identity.input_identity_order == view.input_contract_ids
        assert identity.content_identity_pattern == "sha256:<64-lowercase-hex>"
        assert identity.forbidden_input_identity_fields == (
            "operational_path",
            "filename",
            "timestamp",
            "host",
            "filesystem_metadata",
        )


def test_identity_preimage_declares_closed_input_kinds() -> None:
    assert tuple(kind.value for kind in domain.LogicalViewInputKind) == (
        "PHYSICAL_SOURCE",
        "LOGICAL_VIEW",
    )


def test_cohort_identity_payload_schema_is_exact() -> None:
    identity = _logical_view("VALIDATED_COHORT_VIEW").identity_contract

    assert identity.output_payload_fields == (
        "payload_kind",
        "identity_field",
        "items",
    )
    assert identity.output_payload_kind.value == "ORDERED_IDENTITY_ARRAY"
    assert identity.output_identity_field == "candidate"
    assert identity.complete_row_field_names == ()
    assert identity.row_representation is None


@pytest.mark.parametrize(
    "view_id",
    ("TEMPORAL_COHORT_LINEAGE_VIEW", "TEMPORAL_COHORT_PARENT_EDGE_VIEW"),
)
def test_complete_row_identity_payload_schema_is_exact(view_id: str) -> None:
    identity = _logical_view(view_id).identity_contract

    assert identity.output_payload_fields == (
        "payload_kind",
        "field_names",
        "rows",
    )
    assert identity.output_payload_kind.value == "ORDERED_COMPLETE_ROWS"
    assert identity.output_identity_field is None
    assert identity.complete_row_field_names
    assert identity.row_representation == "ORDERED_ARRAY"


def test_identity_preimage_declares_closed_typed_scalar_encodings() -> None:
    expected = (
        "UTF8_STRING",
        "BOOLEAN",
        "INTEGER",
        "FINITE_BINARY64",
        "NULL",
        "IMMUTABLE_JSON",
    )

    for view in LOGICAL_VIEW_CONTRACTS:
        assert view.identity_contract.typed_scalar_encodings == expected


@pytest.mark.parametrize(
    ("field_name", "invalid_value"),
    (
        ("algorithm", "md5"),
        ("canonicalization", "implementation-default"),
        ("encoding", "UTF-16"),
        ("digest_representation", "bare-hex"),
        ("include_view_id", False),
        ("include_view_contract_version", False),
        ("ordered_input_identities", False),
        ("exclude_operational_paths", False),
    ),
)
def test_identity_contract_rejects_noncanonical_constants(
    field_name: str,
    invalid_value: object,
) -> None:
    identity = _logical_view("VALIDATED_COHORT_VIEW").identity_contract

    with pytest.raises(ValueError):
        replace(identity, **{field_name: invalid_value})


def test_identity_contract_rejects_arbitrary_payload_fields() -> None:
    identity = _logical_view("VALIDATED_COHORT_VIEW").identity_contract

    with pytest.raises(ValueError):
        replace(identity, payload_fields=identity.payload_fields + ("etc",))


def test_filter_contract_rejects_input_binding_mismatch() -> None:
    view = _logical_view("VALIDATED_COHORT_VIEW")

    with pytest.raises(ValueError):
        replace(view, filter_contract=replace(view.filter_contract, input_id="S03"))


def test_filter_contract_rejects_extra_input() -> None:
    view = _logical_view("VALIDATED_COHORT_VIEW")

    with pytest.raises(ValueError):
        replace(view, input_contract_ids=("S04", "S03"))


@pytest.mark.parametrize(
    ("field_name", "invalid_value"),
    (("left_input_id", "S03"), ("right_input_id", "S04")),
)
def test_join_contract_rejects_ordered_input_binding_mismatch(
    field_name: str,
    invalid_value: str,
) -> None:
    view = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW")

    with pytest.raises(ValueError):
        replace(
            view,
            join_contract=replace(view.join_contract, **{field_name: invalid_value}),
        )


def test_join_contract_rejects_duplicate_input_identity() -> None:
    view = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW")

    with pytest.raises(ValueError):
        replace(
            view,
            input_contract_ids=("S02", "S02"),
            join_contract=replace(view.join_contract, right_input_id="S02"),
        )


def test_filter_and_join_contracts_remain_mutually_exclusive() -> None:
    cohort = _logical_view("VALIDATED_COHORT_VIEW")
    lineage = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW")

    with pytest.raises(ValueError):
        replace(cohort, join_contract=lineage.join_contract)
    with pytest.raises(ValueError):
        replace(cohort, filter_contract=None)
    with pytest.raises(ValueError):
        replace(lineage, filter_contract=cohort.filter_contract)
    with pytest.raises(ValueError):
        replace(lineage, join_contract=None)


def test_registry_ordering_modes_are_exact() -> None:
    cohort = _logical_view("VALIDATED_COHORT_VIEW")
    lineage = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW")
    parent = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW")

    assert tuple(term.mode.value for term in cohort.ordering) == ("LEXICAL",)
    assert tuple(term.mode.value for term in lineage.ordering) == (
        "LEXICAL",
        "LEXICAL",
        "LEXICAL",
        "LEXICAL",
        "LEXICAL",
    )
    assert tuple(term.mode.value for term in parent.ordering) == (
        "LEXICAL",
        "ORDINAL_MAPPING",
        "LEXICAL",
    )


def test_lexical_ordering_rejects_ordinal_mapping() -> None:
    lexical = _logical_view("VALIDATED_COHORT_VIEW").ordering[0]

    with pytest.raises(ValueError):
        replace(lexical, ordinal_mapping=(("candidate", 1),))


def test_ordinal_ordering_requires_nonempty_mapping() -> None:
    ordinal = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW").ordering[1]

    with pytest.raises(ValueError):
        replace(ordinal, ordinal_mapping=())


@pytest.mark.parametrize(
    "invalid_mapping",
    (
        (("family", 0),),
        (("family_a", 1), ("family_b", 1)),
        (("family_a", 1), ("family_b", 3)),
        (("", 1),),
    ),
)
def test_ordinal_mapping_rejects_invalid_labels_or_ordinals(
    invalid_mapping: tuple[tuple[str, int], ...],
) -> None:
    ordinal = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW").ordering[1]

    with pytest.raises(ValueError):
        replace(ordinal, ordinal_mapping=invalid_mapping)


@pytest.mark.parametrize("field_name", ("duplicate_key", "conflicting_row"))
def test_duplicate_policy_rejects_non_fail_closed_key_or_conflict(
    field_name: str,
) -> None:
    policy = _logical_view("VALIDATED_COHORT_VIEW").duplicate_policy

    with pytest.raises(ValueError):
        replace(
            policy,
            **{field_name: domain.LogicalViewDuplicateAction.NOT_APPLICABLE},
        )


def test_registry_normalized_row_applicability_is_exact() -> None:
    assert tuple(
        view.duplicate_policy.normalized_output_row.value
        for view in LOGICAL_VIEW_CONTRACTS
    ) == ("NOT_APPLICABLE", "REJECT", "NOT_APPLICABLE")


@pytest.mark.parametrize(
    "changes",
    (
        {"record_count": 0},
        {"identity_count": 0},
        {"record_count": 373, "identity_count": 374},
        {"source_record_count": 373, "record_count": 374},
        {"record_count": 1495, "identity_count": 374, "per_identity_count": 4},
    ),
)
def test_cardinality_contract_rejects_contradictory_counts(
    changes: dict[str, object],
) -> None:
    cardinality = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW").cardinality

    with pytest.raises(ValueError):
        replace(cardinality, **changes)


def test_registry_cardinality_coverage_rules_are_exact() -> None:
    cohort = _logical_view("VALIDATED_COHORT_VIEW").cardinality
    lineage = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").cardinality
    parent = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW").cardinality

    assert cohort.source_record_count == 1125
    assert cohort.per_identity_count is None
    assert cohort.forbid_nonmember_output is True
    assert lineage.complete_coverage is True
    assert lineage.forbid_nonmember_output is True
    assert lineage.per_identity_count is None
    assert parent.complete_coverage is True
    assert parent.forbid_nonmember_output is True
    assert parent.per_identity_count == 4
    assert parent.record_count == parent.identity_count * parent.per_identity_count


def _scalar_encoding(identity: object, scalar_kind: str) -> object:
    return next(
        specification
        for specification in identity.scalar_encoding_contracts
        if specification.scalar_kind.value == scalar_kind
    )


def test_identity_contract_declares_exact_tagged_scalar_encodings() -> None:
    identity = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract
    specifications = identity.scalar_encoding_contracts

    assert tuple(specification.scalar_kind.value for specification in specifications) == (
        "UTF8_STRING",
        "BOOLEAN",
        "INTEGER",
        "FINITE_BINARY64",
        "NULL",
        "IMMUTABLE_JSON",
    )
    assert all(
        specification.tag_field == "type" for specification in specifications
    )
    assert all(
        specification.allow_untagged is False for specification in specifications
    )
    assert all(
        specification.allow_native_json_number is False
        for specification in specifications
    )


def test_scalar_encoding_field_inventories_and_value_representations_are_exact() -> None:
    identity = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract
    expected = {
        "UTF8_STRING": (("type", "value"), "UTF8_STRING_VALUE"),
        "BOOLEAN": (("type", "value"), "JSON_BOOLEAN"),
        "INTEGER": (("type", "value"), "CANONICAL_BASE10_INTEGER_TEXT"),
        "FINITE_BINARY64": (
            ("type", "value"),
            "IEEE754_BINARY64_BIG_ENDIAN_16_LOWERCASE_HEX",
        ),
        "NULL": (("type",), "NO_VALUE"),
        "IMMUTABLE_JSON": (
            ("type", "value"),
            "RECURSIVE_TAGGED_IMMUTABLE_JSON",
        ),
    }

    assert {
        specification.scalar_kind.value: (
            specification.tagged_fields,
            specification.value_representation.value,
        )
        for specification in identity.scalar_encoding_contracts
    } == expected


def test_integer_and_binary64_identity_representations_are_distinct() -> None:
    identity = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract
    integer = _scalar_encoding(identity, "INTEGER")
    binary64 = _scalar_encoding(identity, "FINITE_BINARY64")

    assert integer.value_representation != binary64.value_representation
    assert integer.value_pattern == "-?(0|[1-9][0-9]*)"
    assert binary64.value_pattern == "[0-9a-f]{16}"
    assert binary64.byte_order == "BIG_ENDIAN"
    assert binary64.preserve_signed_zero is True
    assert binary64.prohibit_nonfinite is True
    assert binary64.allow_decimal_binary64 is False


def test_null_scalar_has_no_value_field() -> None:
    identity = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract
    null = _scalar_encoding(identity, "NULL")

    assert null.tagged_fields == ("type",)
    assert null.value_field is None
    assert null.value_pattern is None


def test_immutable_json_scalar_recursion_is_fully_declared() -> None:
    identity = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract
    immutable_json = _scalar_encoding(identity, "IMMUTABLE_JSON")

    assert immutable_json.recursive_typed_values is True
    assert immutable_json.array_order_preserved is True
    assert immutable_json.object_representation == "ORDERED_KEY_VALUE_PAIR_ARRAY"
    assert immutable_json.object_pair_fields == ("key", "typed_value")
    assert immutable_json.object_key_order == "A1_3_VALIDATED_IMMUTABLE_JSON_ORDER"


@pytest.mark.parametrize(
    "changes",
    (
        {"tagged_fields": ("value",)},
        {"tagged_fields": ("type", "value", "extra")},
        {"allow_untagged": True},
    ),
)
def test_scalar_encoding_rejects_missing_extra_or_untagged_fields(
    changes: dict[str, object],
) -> None:
    identity = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract
    integer = _scalar_encoding(identity, "INTEGER")

    with pytest.raises(ValueError):
        replace(integer, **changes)


def test_binary64_encoding_rejects_decimal_representation() -> None:
    identity = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract
    binary64 = _scalar_encoding(identity, "FINITE_BINARY64")

    with pytest.raises(ValueError):
        replace(binary64, allow_decimal_binary64=True)


@pytest.mark.parametrize(
    "invalid_fields",
    ((), ("candidate", "candidate"), ("candidate", "")),
)
def test_complete_row_identity_rejects_invalid_field_inventory(
    invalid_fields: tuple[str, ...],
) -> None:
    identity = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract

    with pytest.raises(ValueError):
        replace(identity, complete_row_field_names=invalid_fields)


def test_complete_row_identity_fields_equal_preserved_source_schema_order() -> None:
    lineage = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract
    parent = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW").identity_contract
    s02 = next(contract for contract in SOURCE_CONTRACTS if contract.contract_id == "S02")
    s10 = next(contract for contract in SOURCE_CONTRACTS if contract.contract_id == "S10")

    assert lineage.complete_row_field_names == tuple(
        field.name for field in s02.physical_schema.fields
    )
    assert parent.complete_row_field_names == tuple(
        field.name for field in s10.physical_schema.fields
    )
    assert _logical_view(
        "VALIDATED_COHORT_VIEW"
    ).identity_contract.complete_row_field_names == ()


def _registry_with_replaced_view(replacement: LogicalViewContract) -> tuple[object, ...]:
    return tuple(
        replacement if view.view_id == replacement.view_id else view
        for view in LOGICAL_VIEW_CONTRACTS
    )


@pytest.mark.parametrize(
    ("view_id", "input_kinds"),
    (
        ("VALIDATED_COHORT_VIEW", (domain.LogicalViewInputKind.LOGICAL_VIEW,)),
        (
            "TEMPORAL_COHORT_LINEAGE_VIEW",
            (
                domain.LogicalViewInputKind.PHYSICAL_SOURCE,
                domain.LogicalViewInputKind.PHYSICAL_SOURCE,
            ),
        ),
    ),
)
def test_registry_rejects_input_kind_authority_mismatch(
    monkeypatch: pytest.MonkeyPatch,
    view_id: str,
    input_kinds: tuple[object, ...],
) -> None:
    view = _logical_view(view_id)
    replacement = replace(
        view,
        identity_contract=replace(view.identity_contract, input_kinds=input_kinds),
    )
    monkeypatch.setattr(
        registry,
        "LOGICAL_VIEW_CONTRACTS",
        _registry_with_replaced_view(replacement),
    )

    with pytest.raises(RuntimeError):
        registry._validate_registry()


def test_registry_rejects_unknown_logical_view_input(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    view = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW")
    replacement = replace(
        view,
        input_contract_ids=("S02", "UNKNOWN_VIEW"),
        join_contract=replace(view.join_contract, right_input_id="UNKNOWN_VIEW"),
        identity_contract=replace(
            view.identity_contract,
            input_identity_order=("S02", "UNKNOWN_VIEW"),
        ),
    )
    monkeypatch.setattr(
        registry,
        "LOGICAL_VIEW_CONTRACTS",
        _registry_with_replaced_view(replacement),
    )

    with pytest.raises(RuntimeError):
        registry._validate_registry()


def test_identity_contract_rejects_input_kind_count_mismatch() -> None:
    identity = _logical_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract

    with pytest.raises(ValueError):
        replace(identity, input_kinds=(domain.LogicalViewInputKind.PHYSICAL_SOURCE,))


@pytest.mark.parametrize("boolean_ordinal", (True, False))
def test_ordering_term_rejects_boolean_ordinals(boolean_ordinal: bool) -> None:
    ordinal = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW").ordering[1]

    with pytest.raises(ValueError, match="exact integer"):
        replace(ordinal, ordinal_mapping=(("only_family", boolean_ordinal),))


@pytest.mark.parametrize(
    ("field_name", "boolean_value"),
    tuple(
        (field_name, boolean_value)
        for field_name in (
            "source_record_count",
            "record_count",
            "identity_count",
            "per_identity_count",
        )
        for boolean_value in (True, False)
    ),
)
def test_cardinality_contract_rejects_boolean_counts(
    field_name: str,
    boolean_value: bool,
) -> None:
    cardinality = domain.LogicalViewCardinalityContract(
        source_record_count=1,
        record_count=1,
        identity_field="candidate",
        identity_count=1,
        per_identity_count=1,
        complete_coverage=True,
        forbid_nonmember_output=True,
    )

    with pytest.raises(ValueError, match="exact integer"):
        replace(cardinality, **{field_name: boolean_value})


def test_exact_integer_one_remains_valid_for_ordinals_and_cardinalities() -> None:
    ordinal = _logical_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW").ordering[1]

    assert replace(ordinal, ordinal_mapping=(("only_family", 1),)).ordinal_mapping == (
        ("only_family", 1),
    )
    assert domain.LogicalViewCardinalityContract(
        source_record_count=1,
        record_count=1,
        identity_field="candidate",
        identity_count=1,
        per_identity_count=1,
        complete_coverage=True,
        forbid_nonmember_output=True,
    ).record_count == 1
