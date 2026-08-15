from __future__ import annotations

import ast
from dataclasses import FrozenInstanceError, fields, is_dataclass, replace
import hashlib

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
    "S01",
    "S02",
    "S03",
    "S04",
    "S05",
    "S06",
    "S07",
    "S10",
    "S11",
    "S12",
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


def test_physical_schema_dataset_identity_fields_follow_format_semantics() -> None:
    for contract in SOURCE_CONTRACTS:
        schema = contract.physical_schema

        if schema is None:
            continue

        field_names = {
            field.name
            for field in schema.fields
        }

        if schema.format == "CSV":
            assert set(schema.dataset.key).issubset(field_names)
            assert set(schema.dataset.grain).issubset(field_names)

        elif schema.format == "JSON":
            assert schema.dataset.grain == ("document",)
            assert schema.dataset.key == ("document",)
            assert schema.dataset.expected_cardinality == 1

        else:
            raise AssertionError(
                f"unexpected physical schema format: {schema.format}"
            )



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


RUNTIME_SOURCE_IDS = ("S08", "S09", "S21")
S21_DECLARED_INVENTORY = (
    "temporal_candidate_year_evidence.csv",
    "temporal_candidate_classification.csv",
    "temporal_candidate_family_membership.csv",
    "temporal_family_summary.csv",
    "temporal_family_year_summary.csv",
    "temporal_exact_zero_reconciliation.csv",
    "reconciliation.json",
    "methodology.md",
    "input_inventory.json",
    "provenance.json",
    "temporal_summary.json",
    "executive_summary.md",
    "markdown_templates.json",
    "manifest.json",
)
RUNTIME_ENTRY_FIELDS = (
    "relative_path",
    "byte_count",
    "sha256",
    "content_bytes",
)
RUNTIME_REQUIRED_EQUAL_FIELDS = (
    "scientific_run_identity",
    "implementation_identity",
    "frozen_input_identities",
    "package_contract_identity",
    "package_contract_version",
    "expected_inventory",
    "entry_ordering",
)
RUNTIME_REQUIRED_DISTINCT_FIELDS = (
    "runtime_role",
    "execution_identity",
    "package_instance_identity",
    "generation_provenance_identity",
    "operational_root_fingerprint",
)


def _runtime_symbol(name: str) -> object:
    return getattr(domain, name)


def _source(source_id: str) -> SourceContract:
    return next(
        contract
        for contract in SOURCE_CONTRACTS
        if contract.contract_id == source_id
    )


def _runtime_contract(source_id: str) -> object:
    contract = _source(source_id)
    return contract.runtime_observation_contract


def _registry_with_replaced_source(
    replacement: SourceContract,
) -> tuple[SourceContract, ...]:
    return tuple(
        replacement if contract.contract_id == replacement.contract_id else contract
        for contract in SOURCE_CONTRACTS
    )


def test_exact_runtime_observation_contract_inventory() -> None:
    observed = tuple(
        contract.contract_id
        for contract in SOURCE_CONTRACTS
        if contract.runtime_observation_contract is not None
    )

    assert observed == RUNTIME_SOURCE_IDS


def test_non_runtime_sources_have_no_runtime_observation_contract() -> None:
    assert all(
        contract.runtime_observation_contract is None
        for contract in SOURCE_CONTRACTS
        if contract.contract_id not in RUNTIME_SOURCE_IDS
    )


def test_runtime_sources_remain_nonpersisted_and_non_identity_bearing() -> None:
    for source_id in RUNTIME_SOURCE_IDS:
        contract = _source(source_id)
        assert contract.category is SourceCategory.RUNTIME_OBSERVATION
        assert contract.persisted is False
        assert contract.in_scientific_identity is False
        assert contract.in_run_identity is False
        assert contract.in_child_package_identity is False


def test_runtime_and_physical_contracts_are_mutually_exclusive() -> None:
    for contract in SOURCE_CONTRACTS:
        assert not (
            contract.runtime_observation_contract is not None
            and contract.physical_schema is not None
        )


def test_runtime_observation_enum_inventories_are_closed_and_exact() -> None:
    expected = {
        "RuntimeObservationRole": (
            "BASELINE",
            "INDEPENDENT_RERUN",
            "FUTURE_TEMPORAL_PACKAGE",
        ),
        "RuntimeEntryOrdering": (
            "UTF8_RELATIVE_PATH",
            "DECLARED_INVENTORY",
        ),
        "RuntimeInventorySource": (
            "AUTHORITY_QUALIFIED_INVOCATION",
            "STATIC_DECLARED",
        ),
        "RuntimeByteEvidencePolicy": ("RETAIN_EXACT_BYTES",),
        "RuntimeMutationDetectionPolicy": (
            "PORTABLE_TWO_PASS_SNAPSHOT_V1",
        ),
        "RuntimeEvidenceAvailability": (
            "NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS",
        ),
    }

    for symbol_name, expected_values in expected.items():
        enum_type = _runtime_symbol(symbol_name)
        assert tuple(member.value for member in enum_type) == expected_values


def test_runtime_metadata_dataclass_symbols_are_public_and_frozen() -> None:
    for symbol_name in (
        "RuntimePathContract",
        "RuntimeEntryContract",
        "RuntimeAuthorityRequirement",
        "RuntimeMutationEvidenceContract",
        "RuntimeFilesystemEvidencePolicy",
        "RuntimePairCompatibilityContract",
        "RuntimeObservationContract",
    ):
        contract_type = _runtime_symbol(symbol_name)
        assert is_dataclass(contract_type)
        assert contract_type.__dataclass_params__.frozen is True


def test_runtime_contract_versions_are_explicit_and_separate() -> None:
    expected_runtime_versions = {"S08": 1, "S09": 1, "S21": 2}
    for source_id in RUNTIME_SOURCE_IDS:
        runtime_contract = _runtime_contract(source_id)
        assert type(runtime_contract.runtime_contract_version) is int
        assert (
            runtime_contract.runtime_contract_version
            == expected_runtime_versions[source_id]
        )
        assert type(runtime_contract.entry_contract.contract_version) is int
        assert runtime_contract.entry_contract.contract_version == 1
        authority = runtime_contract.authority_requirement
        assert type(authority.authority_contract_version) is int
        assert authority.authority_contract_version == 1
        assert not hasattr(runtime_contract, "a1_contract_version")
        assert not hasattr(runtime_contract, "package_contract_version")


@pytest.mark.parametrize("invalid_version", (True, False, 0, -1))
def test_runtime_contract_versions_require_exact_positive_integers(
    invalid_version: object,
) -> None:
    runtime_contract = _runtime_contract("S08")

    with pytest.raises(ValueError, match="exact positive integer"):
        replace(runtime_contract, runtime_contract_version=invalid_version)
    with pytest.raises(ValueError, match="exact positive integer"):
        replace(
            runtime_contract.entry_contract,
            contract_version=invalid_version,
        )
    with pytest.raises(ValueError, match="exact positive integer"):
        replace(
            runtime_contract.authority_requirement,
            authority_contract_version=invalid_version,
        )


def test_runtime_path_contract_is_exact() -> None:
    path = _runtime_contract("S08").entry_contract.path_contract

    assert path.separator == "/"
    assert path.case_sensitive is True
    assert path.unicode_normalization == "NONE"
    assert path.allow_absolute is False
    assert path.allow_empty is False
    assert path.allow_nul is False
    assert path.allow_backslash is False
    assert path.allow_leading_separator is False
    assert path.allow_trailing_separator is False
    assert path.allow_repeated_separator is False
    assert path.allow_dot_component is False
    assert path.allow_dotdot_component is False
    assert path.allow_hidden_if_declared is True
    assert path.allow_nested_if_declared is True
    assert path.normalize_or_repair is False


def test_runtime_path_contract_is_deeply_immutable() -> None:
    path = _runtime_contract("S08").entry_contract.path_contract

    _assert_no_mutable_container(path)
    with pytest.raises(FrozenInstanceError):
        path.separator = "\\"  # type: ignore[misc]


@pytest.mark.parametrize(
    "changes",
    (
        {"separator": "\\"},
        {"case_sensitive": False},
        {"unicode_normalization": "NFC"},
        {"allow_absolute": True},
        {"allow_dotdot_component": True},
        {"normalize_or_repair": True},
    ),
)
def test_runtime_path_contract_rejects_contradictory_configuration(
    changes: dict[str, object],
) -> None:
    path = _runtime_contract("S08").entry_contract.path_contract

    with pytest.raises(ValueError):
        replace(path, **changes)


def test_runtime_entry_contract_field_inventory_is_exact() -> None:
    entry = _runtime_contract("S08").entry_contract

    assert entry.field_order == RUNTIME_ENTRY_FIELDS
    assert entry.relative_path_type == "POSIX_RELATIVE_PATH"
    assert entry.byte_count_type == "EXACT_NONNEGATIVE_INTEGER"
    assert entry.content_bytes_type == "IMMUTABLE_BYTES"
    assert entry.comparison_fields == RUNTIME_ENTRY_FIELDS
    assert entry.persisted is False


def test_runtime_entry_contract_requires_exact_byte_evidence() -> None:
    byte_policy = _runtime_symbol("RuntimeByteEvidencePolicy")
    entry = _runtime_contract("S08").entry_contract

    assert entry.byte_policy is byte_policy.RETAIN_EXACT_BYTES
    assert "content_bytes" in entry.comparison_fields


def test_runtime_entry_contract_uses_raw_sha256_grammar() -> None:
    entry = _runtime_contract("S08").entry_contract

    assert entry.sha256_type == "RAW_SHA256"
    assert entry.sha256_grammar == "[0-9a-f]{64}"


def test_runtime_entry_contract_is_deeply_immutable() -> None:
    entry = _runtime_contract("S08").entry_contract

    _assert_no_mutable_container(entry)
    with pytest.raises(FrozenInstanceError):
        entry.persisted = True  # type: ignore[misc]


@pytest.mark.parametrize(
    "changes",
    (
        {"field_order": RUNTIME_ENTRY_FIELDS[:-1]},
        {"field_order": RUNTIME_ENTRY_FIELDS + ("extra",)},
        {"field_order": tuple(reversed(RUNTIME_ENTRY_FIELDS))},
        {"field_order": ("relative_path",) * 4},
        {"comparison_fields": RUNTIME_ENTRY_FIELDS[:-1]},
        {"persisted": True},
    ),
)
def test_runtime_entry_contract_rejects_invalid_field_or_comparison_inventory(
    changes: dict[str, object],
) -> None:
    entry = _runtime_contract("S08").entry_contract

    with pytest.raises(ValueError):
        replace(entry, **changes)


def test_runtime_authority_requirements_are_exact() -> None:
    authority = _runtime_contract("S08").authority_requirement

    assert authority.required_identity_fields == (
        "execution_identity",
        "scientific_run_identity",
        "implementation_identity",
        "package_instance_identity",
        "generation_provenance_identity",
    )
    assert authority.required_collection_fields == (
        "frozen_input_identities",
    )
    assert authority.required_operational_fields == (
        "operational_root_fingerprint",
    )
    assert authority.authenticated is True
    assert authority.package_contract_identity_required is True
    assert authority.package_contract_version_required is True
    assert authority.inventory_authority_required is True


def test_runtime_authority_requirements_are_deeply_immutable() -> None:
    authority = _runtime_contract("S08").authority_requirement

    _assert_no_mutable_container(authority)
    with pytest.raises(FrozenInstanceError):
        authority.authenticated = False  # type: ignore[misc]


@pytest.mark.parametrize(
    "field_name,invalid_value",
    (
        ("required_identity_fields", ("execution_identity",)),
        (
            "required_identity_fields",
            ("execution_identity", "execution_identity"),
        ),
        (
            "required_identity_fields",
            (
                "execution_identity",
                "scientific_run_identity",
                "implementation_identity",
                "package_instance_identity",
                "generation_provenance_identity",
                "extra",
            ),
        ),
        ("required_collection_fields", ()),
        ("required_operational_fields", ()),
    ),
)
def test_runtime_authority_requirements_reject_missing_duplicate_or_extra_fields(
    field_name: str,
    invalid_value: tuple[str, ...],
) -> None:
    authority = _runtime_contract("S08").authority_requirement

    with pytest.raises(ValueError):
        replace(authority, **{field_name: invalid_value})


@pytest.mark.parametrize(
    "source_id,role_name,counterpart",
    (
        ("S08", "BASELINE", "S09"),
        ("S09", "INDEPENDENT_RERUN", "S08"),
    ),
)
def test_s08_s09_runtime_contracts_are_exact(
    source_id: str,
    role_name: str,
    counterpart: str,
) -> None:
    role = _runtime_symbol("RuntimeObservationRole")
    inventory_source = _runtime_symbol("RuntimeInventorySource")
    ordering = _runtime_symbol("RuntimeEntryOrdering")
    runtime_contract = _runtime_contract(source_id)

    assert runtime_contract.role is getattr(role, role_name)
    assert runtime_contract.inventory_source is inventory_source.AUTHORITY_QUALIFIED_INVOCATION
    assert runtime_contract.ordering is ordering.UTF8_RELATIVE_PATH
    assert runtime_contract.declared_inventory == ()
    assert runtime_contract.expected_cardinality is None
    assert runtime_contract.pair_contract.counterpart_source_id == counterpart


def test_s08_s09_pairing_is_symmetric() -> None:
    s08_pair = _runtime_contract("S08").pair_contract
    s09_pair = _runtime_contract("S09").pair_contract

    assert s08_pair.counterpart_source_id == "S09"
    assert s09_pair.counterpart_source_id == "S08"
    assert s08_pair.require_symmetric_pair is True
    assert s09_pair.require_symmetric_pair is True


def test_runtime_pair_owner_and_counterpart_bindings_are_exact() -> None:
    s08_pair = _runtime_contract("S08").pair_contract
    s09_pair = _runtime_contract("S09").pair_contract

    assert s08_pair.source_id == "S08"
    assert s08_pair.counterpart_source_id == "S09"
    assert s09_pair.source_id == "S09"
    assert s09_pair.counterpart_source_id == "S08"


@pytest.mark.parametrize("source_id", ("S08", "S09"))
def test_runtime_pair_source_id_must_match_owning_source(
    source_id: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = _source(source_id)
    invalid_pair = replace(
        source.runtime_observation_contract.pair_contract,
        source_id="S99",
    )
    invalid_runtime = replace(
        source.runtime_observation_contract,
        pair_contract=invalid_pair,
    )
    replacement = replace(
        source,
        runtime_observation_contract=invalid_runtime,
    )
    monkeypatch.setattr(
        registry,
        "SOURCE_CONTRACTS",
        _registry_with_replaced_source(replacement),
    )

    with pytest.raises(RuntimeError):
        registry._validate_registry()


def test_runtime_pair_compatibility_fields_are_exact() -> None:
    for source_id in ("S08", "S09"):
        pair = _runtime_contract(source_id).pair_contract
        assert pair.required_equal_fields == RUNTIME_REQUIRED_EQUAL_FIELDS
        assert pair.required_distinct_fields == RUNTIME_REQUIRED_DISTINCT_FIELDS
        assert pair.exact_comparison_fields == RUNTIME_ENTRY_FIELDS


def test_runtime_pair_contract_requires_authenticated_independence_provenance() -> None:
    authority = _runtime_contract("S08").authority_requirement
    pair = _runtime_contract("S08").pair_contract

    assert authority.authenticated is True
    assert {
        "execution_identity",
        "package_instance_identity",
        "generation_provenance_identity",
    }.issubset(authority.required_identity_fields)
    assert "operational_root_fingerprint" in authority.required_operational_fields
    assert {
        "execution_identity",
        "package_instance_identity",
        "generation_provenance_identity",
        "operational_root_fingerprint",
    }.issubset(pair.required_distinct_fields)


@pytest.mark.parametrize(
    "field_name,invalid_value",
    (
        ("counterpart_source_id", "S08"),
        ("required_equal_fields", RUNTIME_REQUIRED_EQUAL_FIELDS[:-1]),
        ("required_distinct_fields", RUNTIME_REQUIRED_DISTINCT_FIELDS[:-1]),
        ("exact_comparison_fields", RUNTIME_ENTRY_FIELDS[:-1]),
        ("require_symmetric_pair", False),
    ),
)
def test_runtime_pair_contract_rejects_contradictory_states(
    field_name: str,
    invalid_value: object,
) -> None:
    pair = _runtime_contract("S08").pair_contract

    with pytest.raises(ValueError):
        replace(pair, **{field_name: invalid_value})


def test_s21_runtime_contract_is_exact() -> None:
    role = _runtime_symbol("RuntimeObservationRole")
    inventory_source = _runtime_symbol("RuntimeInventorySource")
    ordering = _runtime_symbol("RuntimeEntryOrdering")
    s21 = _runtime_contract("S21")

    assert s21.role is role.FUTURE_TEMPORAL_PACKAGE
    assert s21.inventory_source is inventory_source.STATIC_DECLARED
    assert s21.ordering is ordering.DECLARED_INVENTORY
    assert s21.expected_cardinality == 14
    assert s21.pair_contract is None


def test_s21_declared_inventory_order_is_exact() -> None:
    assert _runtime_contract("S21").declared_inventory == S21_DECLARED_INVENTORY


def test_s21_manifest_and_prohibited_paths_are_exact() -> None:
    s21 = _runtime_contract("S21")

    assert s21.manifest_path == "manifest.json"
    assert s21.declared_inventory[-1] == "manifest.json"
    assert s21.prohibited_paths == ("research_manifest.json",)
    assert "research_manifest.json" not in s21.declared_inventory
    assert all("/" not in path for path in s21.declared_inventory)


def test_portable_two_pass_mutation_policy_is_exact() -> None:
    mutation_policy = _runtime_symbol("RuntimeMutationDetectionPolicy")
    runtime_contract = _runtime_contract("S08")
    evidence = runtime_contract.mutation_evidence_contract

    assert runtime_contract.mutation_policy is mutation_policy.PORTABLE_TWO_PASS_SNAPSHOT_V1
    assert evidence.required_steps == (
        "root_metadata_before",
        "first_inventory",
        "file_metadata_before_read",
        "first_complete_bytes",
        "file_metadata_after_read",
        "second_inventory",
        "second_complete_bytes",
        "exact_cross_pass_equality",
    )
    assert evidence.file_metadata_fields == (
        "file_type",
        "device_identifier",
        "file_identifier",
        "size",
        "mtime_ns",
    )
    assert evidence.root_metadata_fields == (
        "file_type",
        "device_identifier",
        "file_identifier",
        "mtime_ns",
    )


def test_linux_hardening_is_not_a_runtime_semantic_mode() -> None:
    mutation_policy = _runtime_symbol("RuntimeMutationDetectionPolicy")

    assert not hasattr(mutation_policy, "LINUX_DESCRIPTOR_HARDENED")


def test_mutation_policy_metadata_is_deeply_immutable() -> None:
    runtime_contract = _runtime_contract("S08")

    _assert_no_mutable_container(runtime_contract.mutation_evidence_contract)


@pytest.mark.parametrize(
    "field_name,invalid_value",
    (
        ("required_steps", ("first_inventory",)),
        ("file_metadata_fields", ("file_type",)),
        ("root_metadata_fields", ("file_type",)),
        (
            "required_steps",
            ("root_metadata_before", "root_metadata_before"),
        ),
    ),
)
def test_mutation_evidence_contract_rejects_invalid_inventories(
    field_name: str,
    invalid_value: tuple[str, ...],
) -> None:
    evidence = _runtime_contract("S08").mutation_evidence_contract

    with pytest.raises(ValueError):
        replace(evidence, **{field_name: invalid_value})


def test_runtime_filesystem_evidence_policy_is_exact() -> None:
    expected_rejections = (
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
    for source_id in RUNTIME_SOURCE_IDS:
        runtime_contract = _runtime_contract(source_id)
        policy = runtime_contract.filesystem_evidence_policy
        assert policy.rejected_evidence == expected_rejections
        assert policy.directories_are_traversal_only is True
        assert policy.directories_are_package_entries is False
        _assert_no_mutable_container(policy)

    assert _runtime_contract("S08").allow_nested_declared_paths is True
    assert _runtime_contract("S09").allow_nested_declared_paths is True
    assert _runtime_contract("S21").allow_nested_declared_paths is False


@pytest.mark.parametrize(
    "changes",
    (
        {"rejected_evidence": ("root_symlink",)},
        {"rejected_evidence": ("root_symlink", "root_symlink")},
        {"directories_are_traversal_only": False},
        {"directories_are_package_entries": True},
    ),
)
def test_filesystem_evidence_policy_rejects_contradictory_states(
    changes: dict[str, object],
) -> None:
    policy = _runtime_contract("S08").filesystem_evidence_policy

    with pytest.raises(ValueError):
        replace(policy, **changes)


def test_runtime_contract_owns_normalized_policy_metadata() -> None:
    for source_id in RUNTIME_SOURCE_IDS:
        runtime_contract = _runtime_contract(source_id)
        assert isinstance(
            runtime_contract.mutation_evidence_contract,
            _runtime_symbol("RuntimeMutationEvidenceContract"),
        )
        assert isinstance(
            runtime_contract.filesystem_evidence_policy,
            _runtime_symbol("RuntimeFilesystemEvidencePolicy"),
        )
        assert not hasattr(runtime_contract, "mutation_required_steps")
        assert not hasattr(runtime_contract, "rejected_filesystem_evidence")


def test_runtime_pair_shares_normalized_policy_metadata() -> None:
    s08 = _runtime_contract("S08")
    s09 = _runtime_contract("S09")

    assert s08.mutation_policy is s09.mutation_policy
    assert s08.mutation_evidence_contract == s09.mutation_evidence_contract
    assert s08.filesystem_evidence_policy == s09.filesystem_evidence_policy


@pytest.mark.parametrize(
    "source_id,invalid_value",
    (("S08", False), ("S09", False), ("S21", True)),
)
def test_runtime_contract_rejects_wrong_nested_path_policy(
    source_id: str,
    invalid_value: bool,
) -> None:
    runtime_contract = _runtime_contract(source_id)

    with pytest.raises(ValueError):
        replace(runtime_contract, allow_nested_declared_paths=invalid_value)


def test_runtime_missing_evidence_state_is_exact() -> None:
    availability = _runtime_symbol("RuntimeEvidenceAvailability")

    for source_id in RUNTIME_SOURCE_IDS:
        assert (
            _runtime_contract(source_id).availability_when_missing
            is availability.NON_EVALUABLE_UNTIL_EVIDENCE_EXISTS
        )


def test_runtime_observations_define_no_new_identity() -> None:
    for source_id in RUNTIME_SOURCE_IDS:
        runtime_contract = _runtime_contract(source_id)
        assert not hasattr(runtime_contract, "identity_contract")
        assert not hasattr(runtime_contract, "observation_identity")


def test_source_contract_rejects_invalid_runtime_contract_attachments() -> None:
    runtime_contract = _runtime_contract("S08")

    with pytest.raises(ValueError):
        replace(_source("S08"), runtime_observation_contract=None)
    with pytest.raises(ValueError):
        replace(_source("S01"), runtime_observation_contract=runtime_contract)
    with pytest.raises(ValueError):
        replace(
            _source("S08"),
            physical_schema=_source("S02").physical_schema,
        )
    with pytest.raises(ValueError):
        replace(_source("S08"), persisted=True)
    with pytest.raises(ValueError):
        replace(_source("S08"), in_scientific_identity=True)
    with pytest.raises(ValueError):
        replace(_source("S08"), in_run_identity=True)
    with pytest.raises(ValueError):
        replace(_source("S08"), in_child_package_identity=True)


def test_runtime_registry_cross_entry_invariants_are_enforced(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    replacement = replace(
        _source("S08"),
        category=SourceCategory.DERIVED_STUDY_OUTPUT,
        runtime_observation_contract=None,
    )
    monkeypatch.setattr(
        registry,
        "SOURCE_CONTRACTS",
        _registry_with_replaced_source(replacement),
    )

    with pytest.raises(RuntimeError):
        registry._validate_registry()


def test_runtime_registry_rejects_a_fourth_runtime_contract(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    replacement = replace(
        _source("S15"),
        category=SourceCategory.RUNTIME_OBSERVATION,
        runtime_observation_contract=_runtime_contract("S08"),
    )
    monkeypatch.setattr(
        registry,
        "SOURCE_CONTRACTS",
        _registry_with_replaced_source(replacement),
    )

    with pytest.raises(RuntimeError):
        registry._validate_registry()


def test_runtime_registry_rejects_wrong_source_to_role_mapping(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    s08_runtime = _runtime_contract("S08")
    s09_runtime = _runtime_contract("S09")
    replacements = {
        "S08": replace(_source("S08"), runtime_observation_contract=s09_runtime),
        "S09": replace(_source("S09"), runtime_observation_contract=s08_runtime),
    }
    monkeypatch.setattr(
        registry,
        "SOURCE_CONTRACTS",
        tuple(replacements.get(value.contract_id, value) for value in SOURCE_CONTRACTS),
    )

    with pytest.raises(RuntimeError):
        registry._validate_registry()


def test_runtime_registry_metadata_has_no_execution_or_publication_dependency() -> None:
    forbidden_module_roots = {
        "hashlib",
        "os",
        "pathlib",
        "src.research.analysis",
        "src.research.temporal_stability.runtime_observations",
    }

    for module in (domain, registry):
        imported_modules = {
            getattr(value, "__module__", "")
            for value in module.__dict__.values()
        }
        assert imported_modules.isdisjoint(forbidden_module_roots)


FUTURE_PACKAGE_CONTRACT_IDENTITY = (
    "sha256:d5d6128fbef86af3a7f9d951bfad4ed20224c3803756a1237912e719a59d88b1"
)
FUTURE_PACKAGE_SOURCE_DIGEST = (
    "283556191a0e960f7c1817c3805ea3facef3830fa4fe2cb5d99d1486245d2d10"
)
FUTURE_PACKAGE_AUTHORITY_FIELDS = (
    "contract_identity",
    "contract_version",
    "source_contract_id",
    "source_artifact_sha256",
    "source_json_pointer",
    "role",
    "declared_inventory",
    "ordering",
    "expected_cardinality",
    "manifest_path",
    "prohibited_paths",
    "allow_nested_declared_paths",
    "manifest_contract_authority",
)
FUTURE_PACKAGE_CANONICAL_BYTES = (
    b'{"authority_kind":"MDE_FUTURE_TEMPORAL_PACKAGE_CONTRACT",'
    b'"package_contract_version":1,'
    b'"source_artifact_sha256":"283556191a0e960f7c1817c3805ea3facef3830fa4fe2cb5d99d1486245d2d10",'
    b'"source_contract_id":"S13",'
    b'"source_json_pointer":"/future_publication_contract"}'
)


class _FuturePackageIntSubclass(int):
    pass


def _future_package_authority() -> object:
    return registry.get_future_package_contract_authority()


def test_future_package_contract_authority_is_public_frozen_domain_type() -> None:
    authority_type = getattr(domain, "FuturePackageContractAuthority")
    authority = _future_package_authority()

    assert is_dataclass(authority_type)
    assert authority_type.__dataclass_params__.frozen is True
    assert type(authority) is authority_type
    assert tuple(field.name for field in fields(authority_type)) == (
        FUTURE_PACKAGE_AUTHORITY_FIELDS
    )

    with pytest.raises(FrozenInstanceError):
        authority.contract_version = 2  # type: ignore[misc]


def test_future_package_contract_authority_source_and_identity_are_exact() -> None:
    authority = _future_package_authority()

    assert authority.contract_identity == FUTURE_PACKAGE_CONTRACT_IDENTITY
    assert type(authority.contract_version) is int
    assert authority.contract_version == 1
    assert authority.source_contract_id == "S13"
    assert authority.source_artifact_sha256 == FUTURE_PACKAGE_SOURCE_DIGEST
    assert authority.source_json_pointer == "/future_publication_contract"


def test_future_package_contract_identity_preimage_is_independently_reproducible() -> None:
    expected_text = (
        '{"authority_kind":"MDE_FUTURE_TEMPORAL_PACKAGE_CONTRACT",'
        '"package_contract_version":1,'
        '"source_artifact_sha256":"'
        + FUTURE_PACKAGE_SOURCE_DIGEST
        + '","source_contract_id":"S13",'
        '"source_json_pointer":"/future_publication_contract"}'
    )

    assert expected_text.encode("utf-8") == FUTURE_PACKAGE_CANONICAL_BYTES
    assert (
        "sha256:" + hashlib.sha256(FUTURE_PACKAGE_CANONICAL_BYTES).hexdigest()
        == FUTURE_PACKAGE_CONTRACT_IDENTITY
    )


def test_future_package_contract_authority_owns_exact_s21_package_shape() -> None:
    role = _runtime_symbol("RuntimeObservationRole")
    ordering = _runtime_symbol("RuntimeEntryOrdering")
    authority = _future_package_authority()

    assert authority.role is role.FUTURE_TEMPORAL_PACKAGE
    assert authority.declared_inventory == S21_DECLARED_INVENTORY
    assert type(authority.declared_inventory) is tuple
    assert len(set(authority.declared_inventory)) == 14
    assert authority.ordering is ordering.DECLARED_INVENTORY
    assert type(authority.expected_cardinality) is int
    assert authority.expected_cardinality == 14
    assert authority.manifest_path == "manifest.json"
    assert authority.declared_inventory[-1] == authority.manifest_path
    assert authority.prohibited_paths == ("research_manifest.json",)
    assert type(authority.prohibited_paths) is tuple
    assert type(authority.allow_nested_declared_paths) is bool
    assert authority.allow_nested_declared_paths is False
    assert all("/" not in path for path in authority.declared_inventory)


def test_future_package_contract_authority_is_deeply_immutable_and_deterministic() -> None:
    first = _future_package_authority()
    second = _future_package_authority()

    assert first == second
    assert first is second
    _assert_no_mutable_container(first)
    assert not any(
        hasattr(first, attribute)
        for attribute in ("path", "file", "handle", "parser")
    )


@pytest.mark.parametrize(
    "changes",
    (
        {"contract_identity": "0" * 64},
        {"contract_identity": "sha256:" + "A" * 64},
        {"contract_version": True},
        {"contract_version": _FuturePackageIntSubclass(1)},
        {"contract_version": 0},
        {"source_contract_id": ""},
        {"source_contract_id": b"S13"},
        {"source_artifact_sha256": "sha256:" + "0" * 64},
        {"source_artifact_sha256": "A" * 64},
        {"source_json_pointer": "#/future_publication_contract"},
        {"role": None},
        {"ordering": None},
        {"expected_cardinality": True},
        {"expected_cardinality": _FuturePackageIntSubclass(14)},
        {"expected_cardinality": 13},
        {"manifest_path": "other.json"},
        {"prohibited_paths": ["research_manifest.json"]},
        {"prohibited_paths": ("other.json", "other.json")},
        {"allow_nested_declared_paths": 0},
    ),
)
def test_future_package_contract_authority_rejects_invalid_values(
    changes: dict[str, object],
) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_future_package_authority(), **changes)


def test_future_package_contract_authority_rejects_invalid_inventory() -> None:
    authority = _future_package_authority()

    for inventory in (
        list(S21_DECLARED_INVENTORY),
        S21_DECLARED_INVENTORY[:-1],
        S21_DECLARED_INVENTORY[:-1] + (S21_DECLARED_INVENTORY[0],),
        S21_DECLARED_INVENTORY[:-1] + (1,),
        S21_DECLARED_INVENTORY[:-1] + ("nested/manifest.json",),
    ):
        with pytest.raises((TypeError, ValueError)):
            replace(authority, declared_inventory=inventory)


LOCALLY_VALID_NONCANONICAL_FUTURE_PACKAGE_AUTHORITIES = (
    {"contract_identity": "sha256:" + "0" * 64},
    {"contract_version": 2},
    {"source_contract_id": "S12"},
    {"source_artifact_sha256": "0" * 64},
    {"source_json_pointer": "/another_contract"},
    {"role": domain.RuntimeObservationRole.BASELINE},
    {
        "declared_inventory": (
            "another_artifact.csv",
        )
        + S21_DECLARED_INVENTORY[1:],
    },
    {"ordering": domain.RuntimeEntryOrdering.UTF8_RELATIVE_PATH},
    {
        "declared_inventory": ("manifest.json",),
        "expected_cardinality": 1,
    },
    {
        "declared_inventory": S21_DECLARED_INVENTORY[:-1]
        + ("another_manifest.json",),
        "manifest_path": "another_manifest.json",
    },
    {"prohibited_paths": ("another_prohibited.json",)},
    {"allow_nested_declared_paths": True},
)


@pytest.mark.parametrize(
    "changes",
    LOCALLY_VALID_NONCANONICAL_FUTURE_PACKAGE_AUTHORITIES,
)
def test_future_package_authority_locally_valid_noncanonical_values_construct(
    changes: dict[str, object],
) -> None:
    authority = replace(_future_package_authority(), **changes)

    assert type(authority) is type(_future_package_authority())
    for field_name, expected in changes.items():
        assert getattr(authority, field_name) == expected


def test_s21_runtime_contract_references_canonical_package_authority() -> None:
    s21 = _runtime_contract("S21")
    authority = _future_package_authority()

    assert s21.future_package_contract_authority is authority
    assert s21.future_package_contract_authority.contract_identity == (
        FUTURE_PACKAGE_CONTRACT_IDENTITY
    )
    assert s21.future_package_contract_authority.contract_version == 1


def test_s21_runtime_contract_agrees_with_package_authority() -> None:
    s21 = _runtime_contract("S21")
    authority = _future_package_authority()

    for field_name in (
        "role",
        "declared_inventory",
        "ordering",
        "expected_cardinality",
        "manifest_path",
        "prohibited_paths",
        "allow_nested_declared_paths",
    ):
        assert getattr(s21, field_name) == getattr(authority, field_name)


def test_s08_and_s09_have_no_s21_package_contract_authority_binding() -> None:
    for source_id in ("S08", "S09"):
        runtime_contract = _runtime_contract(source_id)
        assert runtime_contract.runtime_contract_version == 1
        assert runtime_contract.future_package_contract_authority is None
        assert runtime_contract.authority_requirement.package_contract_identity_required
        assert runtime_contract.authority_requirement.package_contract_version_required


@pytest.mark.parametrize(
    "authority_changes",
    LOCALLY_VALID_NONCANONICAL_FUTURE_PACKAGE_AUTHORITIES,
)
def test_registry_rejects_mutated_s21_package_authority_binding(
    monkeypatch: pytest.MonkeyPatch,
    authority_changes: dict[str, object],
) -> None:
    authority = _future_package_authority()
    mutated_authority = replace(authority, **authority_changes)
    mutated_runtime = replace(
        _runtime_contract("S21"),
        future_package_contract_authority=mutated_authority,
    )
    mutated_source = replace(
        _source("S21"),
        runtime_observation_contract=mutated_runtime,
    )
    monkeypatch.setattr(
        registry,
        "SOURCE_CONTRACTS",
        _registry_with_replaced_source(mutated_source),
    )

    with pytest.raises(RuntimeError):
        registry._validate_registry()


def test_registry_rejects_missing_or_wrong_s21_package_authority_type() -> None:
    s21 = _runtime_contract("S21")

    for invalid_authority in (None, object()):
        with pytest.raises((TypeError, ValueError)):
            replace(
                s21,
                future_package_contract_authority=invalid_authority,
            )


def _imported_module_names(source: str) -> tuple[str, ...]:
    names: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            names.append(node.module)
    return tuple(names)


def _is_forbidden_s21_dependency(module_name: str) -> bool:
    if module_name == "src.research.analysis" or module_name.startswith(
        "src.research.analysis."
    ):
        return True
    segments = tuple(segment.lower() for segment in module_name.split("."))
    return any(segment in {"a7", "a7_primitives"} for segment in segments)


def test_s21_registry_metadata_has_no_publication_core_or_a7_dependency() -> None:
    assert _is_forbidden_s21_dependency(
        "src.research.analysis.publication_package_contract"
    )
    assert _is_forbidden_s21_dependency(
        "src.research.analysis.publication_package_domain"
    )
    assert _is_forbidden_s21_dependency(
        "src.research.analysis.publication_package_identity"
    )
    assert _is_forbidden_s21_dependency(
        "src.research.analysis.publication_package_verifier"
    )
    assert _is_forbidden_s21_dependency(
        "src.research.analysis.publication_filesystem_publisher"
    )
    assert _is_forbidden_s21_dependency("src.research.temporal_stability.a7")
    assert _is_forbidden_s21_dependency(
        "src.research.temporal_stability.a7_primitives"
    )
    assert not _is_forbidden_s21_dependency(FUTURE_PACKAGE_CONTRACT_IDENTITY)
    assert not _is_forbidden_s21_dependency("comment containing a7 is data")

    for module_path in (domain.__file__, registry.__file__):
        assert module_path is not None
        with open(module_path, encoding="utf-8") as source_file:
            imported_modules = _imported_module_names(source_file.read())
        assert not any(
            _is_forbidden_s21_dependency(name) for name in imported_modules
        )

# A1 S21 MANIFEST-CONTRACT AUTHORITY RED

FUTURE_MANIFEST_CONTRACT_IDENTITY = (
    "sha256:"
    "7d6f3460f66fb2dc9f692abb57a67cf354b6733972496be54e0406b9802e5b91"
)
FUTURE_MANIFEST_ORDER = (
    "executive_summary.md",
    "input_inventory.json",
    "markdown_templates.json",
    "methodology.md",
    "provenance.json",
    "reconciliation.json",
    "temporal_candidate_classification.csv",
    "temporal_candidate_family_membership.csv",
    "temporal_candidate_year_evidence.csv",
    "temporal_exact_zero_reconciliation.csv",
    "temporal_family_summary.csv",
    "temporal_family_year_summary.csv",
    "temporal_summary.json",
)
FUTURE_MANIFEST_DOCUMENT_KEYS = (
    "schema_version",
    "run_id",
    "ordered_artifacts",
    "artifacts",
)
FUTURE_MANIFEST_ARTIFACT_VALUE_KEYS = (
    "bytes",
    "sha256",
)


def _future_manifest_authority() -> object:
    return _future_package_authority().manifest_contract_authority


def test_future_manifest_contract_authority_domain_boundary_exists() -> None:
    authority_type = domain.FutureManifestContractAuthority

    assert is_dataclass(authority_type)
    assert authority_type.__dataclass_params__.frozen is True
    assert tuple(field.name for field in fields(authority_type)) == (
        "contract_identity",
        "contract_version",
        "source_contract_id",
        "source_artifact_sha256",
        "schema_json_pointer",
        "manifest_json_pointer",
        "publication_json_pointer",
        "run_identity_json_pointer",
        "required_document_keys",
        "schema_version",
        "run_id_grammar",
        "run_id_authority_field",
        "ordered_artifacts",
        "artifact_value_keys",
        "manifest_path",
        "manifest_self_excluded",
        "exact_document_keys",
        "canonical_json_required",
    )


def test_s21_owns_exact_manifest_contract_authority() -> None:
    package_authority = _future_package_authority()
    manifest_authority = _future_manifest_authority()

    assert type(manifest_authority) is domain.FutureManifestContractAuthority
    assert package_authority.manifest_contract_authority is manifest_authority
    assert manifest_authority.contract_identity == (
        FUTURE_MANIFEST_CONTRACT_IDENTITY
    )
    assert manifest_authority.contract_version == 1

    assert package_authority.contract_identity == (
        FUTURE_PACKAGE_CONTRACT_IDENTITY
    )


def test_future_manifest_authority_binds_exact_s13_sources() -> None:
    authority = _future_manifest_authority()

    assert authority.source_contract_id == "S13"
    assert authority.source_artifact_sha256 == (
        "283556191a0e960f7c1817c3805ea3face"
        "f3830fa4fe2cb5d99d1486245d2d10"
    )
    assert authority.schema_json_pointer == (
        "/future_json_schemas/manifest.json"
    )
    assert authority.manifest_json_pointer == (
        "/future_manifest_contract"
    )
    assert authority.publication_json_pointer == (
        "/future_publication_contract"
    )
    assert authority.run_identity_json_pointer == (
        "/future_run_identity_contract"
    )


def test_future_manifest_authority_freezes_exact_document_contract() -> None:
    authority = _future_manifest_authority()

    assert authority.required_document_keys == (
        FUTURE_MANIFEST_DOCUMENT_KEYS
    )
    assert authority.schema_version == 1
    assert authority.run_id_grammar == (
        "sha256:<64 lowercase hexadecimal>"
    )
    assert authority.run_id_authority_field == (
        "scientific_run_identity"
    )
    assert authority.artifact_value_keys == (
        FUTURE_MANIFEST_ARTIFACT_VALUE_KEYS
    )
    assert authority.manifest_path == "manifest.json"
    assert authority.manifest_self_excluded is True
    assert authority.exact_document_keys is True
    assert authority.canonical_json_required is True


def test_future_manifest_authority_freezes_exact_manifest_order() -> None:
    authority = _future_manifest_authority()

    assert authority.ordered_artifacts == FUTURE_MANIFEST_ORDER
    assert len(authority.ordered_artifacts) == 13
    assert authority.ordered_artifacts == tuple(
        sorted(authority.ordered_artifacts)
    )
    assert "manifest.json" not in authority.ordered_artifacts
    assert set(authority.ordered_artifacts) == (
        set(S21_DECLARED_INVENTORY) - {"manifest.json"}
    )


def test_future_manifest_authority_is_deeply_immutable() -> None:
    authority = _future_manifest_authority()

    _assert_no_mutable_container(authority)

    with pytest.raises(FrozenInstanceError):
        authority.schema_version = 2  # type: ignore[misc]

    with pytest.raises(FrozenInstanceError):
        authority.ordered_artifacts = ()  # type: ignore[misc]


STRUCTURALLY_INVALID_FUTURE_MANIFEST_AUTHORITIES = (
    {"contract_identity": "0" * 64},
    {"contract_identity": "sha256:" + "A" * 64},
    {"contract_version": True},
    {"contract_version": 0},
    {"source_contract_id": ""},
    {"source_contract_id": b"S13"},
    {"source_artifact_sha256": "sha256:" + "0" * 64},
    {"source_artifact_sha256": "A" * 64},
    {"schema_json_pointer": "#/manifest"},
    {"manifest_json_pointer": b"/future_manifest_contract"},
    {"publication_json_pointer": ""},
    {"run_identity_json_pointer": "relative"},
    {"required_document_keys": list(FUTURE_MANIFEST_DOCUMENT_KEYS)},
    {"required_document_keys": ("schema_version", "schema_version")},
    {"schema_version": True},
    {"schema_version": 0},
    {"run_id_grammar": ""},
    {"run_id_authority_field": b"scientific_run_identity"},
    {"ordered_artifacts": list(FUTURE_MANIFEST_ORDER)},
    {"ordered_artifacts": ("../escape",)},
    {"artifact_value_keys": ["bytes", "sha256"]},
    {"artifact_value_keys": ("bytes", "bytes")},
    {"manifest_path": ""},
    {"manifest_path": "../manifest.json"},
    {"manifest_self_excluded": 1},
    {"exact_document_keys": 1},
    {"canonical_json_required": 1},
)

LOCALLY_VALID_NONCANONICAL_FUTURE_MANIFEST_AUTHORITIES = (
    {"contract_identity": "sha256:" + "0" * 64},
    {"contract_version": 2},
    {"source_contract_id": "S14"},
    {"source_artifact_sha256": "0" * 64},
    {"schema_json_pointer": "/other_schema"},
    {"manifest_json_pointer": "/other_manifest_contract"},
    {"publication_json_pointer": "/other_publication_contract"},
    {"run_identity_json_pointer": "/other_run_identity_contract"},
    {"required_document_keys": FUTURE_MANIFEST_DOCUMENT_KEYS[:-1]},
    {"schema_version": 2},
    {"run_id_grammar": "sha256:any"},
    {"run_id_authority_field": "execution_identity"},
    {"ordered_artifacts": FUTURE_MANIFEST_ORDER[::-1]},
    {"artifact_value_keys": ("sha256", "bytes")},
    {"manifest_path": "other.json"},
    {"manifest_self_excluded": False},
    {"exact_document_keys": False},
    {"canonical_json_required": False},
)


@pytest.mark.parametrize(
    "changes",
    STRUCTURALLY_INVALID_FUTURE_MANIFEST_AUTHORITIES,
)
def test_future_manifest_authority_rejects_structurally_invalid_values(
    changes: dict[str, object],
) -> None:
    with pytest.raises((TypeError, ValueError)):
        replace(_future_manifest_authority(), **changes)


@pytest.mark.parametrize(
    "changes",
    LOCALLY_VALID_NONCANONICAL_FUTURE_MANIFEST_AUTHORITIES,
)
def test_future_manifest_authority_locally_valid_noncanonical_values_construct(
    changes: dict[str, object],
) -> None:
    authority = replace(_future_manifest_authority(), **changes)

    assert type(authority) is domain.FutureManifestContractAuthority
    for field_name, expected in changes.items():
        assert getattr(authority, field_name) == expected


def test_future_package_authority_rejects_missing_or_wrong_manifest_authority(
) -> None:
    package_authority = _future_package_authority()

    for invalid in (None, object()):
        with pytest.raises((TypeError, ValueError)):
            replace(
                package_authority,
                manifest_contract_authority=invalid,
            )


@pytest.mark.parametrize(
    "changes",
    LOCALLY_VALID_NONCANONICAL_FUTURE_MANIFEST_AUTHORITIES,
)
def test_registry_rejects_mutated_s21_manifest_authority(
    monkeypatch: pytest.MonkeyPatch,
    changes: dict[str, object],
) -> None:
    package_authority = _future_package_authority()
    mutated_manifest_authority = replace(
        _future_manifest_authority(),
        **changes,
    )
    mutated_package_authority = replace(
        package_authority,
        manifest_contract_authority=mutated_manifest_authority,
    )
    mutated_runtime = replace(
        _runtime_contract("S21"),
        future_package_contract_authority=mutated_package_authority,
    )
    mutated_source = replace(
        _source("S21"),
        runtime_observation_contract=mutated_runtime,
    )
    monkeypatch.setattr(
        registry,
        "SOURCE_CONTRACTS",
        _registry_with_replaced_source(mutated_source),
    )

    with pytest.raises(RuntimeError):
        registry._validate_registry()


def test_s08_and_s09_have_no_manifest_contract_authority() -> None:
    for source_id in ("S08", "S09"):
        runtime_contract = _runtime_contract(source_id)
        assert runtime_contract.future_package_contract_authority is None
