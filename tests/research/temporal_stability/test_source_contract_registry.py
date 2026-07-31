from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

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
