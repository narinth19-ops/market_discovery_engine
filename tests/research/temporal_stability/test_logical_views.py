from __future__ import annotations

import ast
import dataclasses
import hashlib
import inspect
from dataclasses import FrozenInstanceError, replace
from pathlib import Path
from types import MappingProxyType

import pytest

from tests.research.temporal_stability._test_physical_factory import (
    forge_validated_physical_dataset,
)

from src.research.temporal_stability.logical_views import (
    LogicalViewValidationError,
    ValidatedCohortView,
    ValidatedLogicalView,
    build_temporal_cohort_lineage_view,
    build_temporal_cohort_parent_edge_view,
    build_validated_cohort_view,
)
from src.research.temporal_stability import logical_views
from src.research.temporal_stability.physical_schema_validation import (
    ImmutableJSONArray,
    ImmutableJSONObject,
    ValidatedPhysicalDataset,
    _PHYSICAL_DATASET_TOKEN,
)
from src.research.temporal_stability.source_authority import (
    ValidatedAuthorityResult,
)
from src.research.temporal_stability.source_contract_domain import (
    A1FailureCode,
    LogicalViewCardinalityContract,
    LogicalViewIdentityPayload,
    LogicalViewOrderingMode,
    LogicalViewOutputPayloadKind,
)
from src.research.temporal_stability.source_contract_registry import (
    get_logical_views,
    get_source_contract,
)


_PHYSICAL_TEST_BYTES = b"immutable validated physical bytes"
_DIGEST_A = hashlib.sha256(_PHYSICAL_TEST_BYTES).hexdigest()
_DIGEST_B = "b" * 64
_FAMILIES = (
    "breakout_strength_bucket",
    "parkinson_volatility_regime",
    "pdh_distance_bucket",
    "pdl_distance_bucket",
    "range_compression_regime",
    "session",
    "weekday",
)


def _registry_view(view_id: str):
    return next(view for view in get_logical_views() if view.view_id == view_id)


def _field_names(source_id: str) -> tuple[str, ...]:
    schema = get_source_contract(source_id).physical_schema
    assert schema is not None
    return tuple(field.name for field in schema.fields)


def _record(source_id: str, **overrides: object) -> tuple[object, ...]:
    defaults: dict[str, object]
    if source_id == "S04":
        defaults = {
            "candidate": "candidate-a",
            "years_tested": 11,
            "total_trades": 100,
            "mean_profit_factor": 1.2,
            "median_profit_factor": 1.1,
            "mean_r": 0.1,
            "profitable_years": 8,
            "consistency": 0.8,
            "robustness_score": 0.7,
            "sample_size": 100,
            "mean_return": 0.01,
            "effect_size": 0.2,
            "statistical_power": 0.9,
            "p_value": 0.01,
            "fdr_rank": 1,
            "fdr_threshold": 0.02,
            "adjusted_p_value": 0.015,
            "is_significant": True,
        }
    elif source_id == "S02":
        defaults = {
            "lineage_id": "lineage-a",
            "candidate": "candidate-a",
            "candidate_selected": True,
            "membership_status": "member",
            "relationship": "canonical",
            "canonical_pattern": "pattern-a",
            "canonical_rank": 1,
            "canonical_selection_reason": "frozen",
            "cluster_id": None,
            "cluster_representative": False,
            "similarity_to_representative": 1.0,
        }
    elif source_id == "S10":
        defaults = {
            "child_candidate": "candidate-a",
            "child_depth": 4,
            "removed_property_name": "session",
            "removed_property_value": "London",
            "parent_candidate": "noncohort-parent",
            "parent_depth": 3,
            "child_source_run_id": "child-run",
            "lattice_run_id": "lattice-run",
            "contract_version": "1",
            "canonicalization_version": "1",
        }
    else:  # pragma: no cover - test helper guard
        raise AssertionError(source_id)
    defaults.update(overrides)
    return tuple(defaults[name] for name in _field_names(source_id))


def _physical_dataset(
    source_id: str,
    rows: tuple[tuple[object, ...], ...],
    *,
    digest: str = _DIGEST_A,
) -> ValidatedPhysicalDataset:
    return ValidatedPhysicalDataset(
        source_id=source_id,
        raw_bytes=_PHYSICAL_TEST_BYTES,
        sha256=digest,
        byte_count=34,
        authority_type=get_source_contract(source_id).authority.authority_type,
        contract_version=1,
        source_schema_version=1,
        format="CSV",
        field_names=_field_names(source_id),
        rows=rows,
        _token=_PHYSICAL_DATASET_TOKEN,
    )


def _small_contract(
    view_id: str,
    *,
    source_count: int,
    record_count: int,
    identity_count: int,
    per_identity_count: int | None = None,
):
    contract = _registry_view(view_id)
    cardinality = replace(
        contract.cardinality,
        source_record_count=source_count,
        record_count=record_count,
        identity_count=identity_count,
        per_identity_count=per_identity_count,
    )
    return replace(contract, cardinality=cardinality)


def _install_contract(monkeypatch: pytest.MonkeyPatch, contract: object) -> None:
    monkeypatch.setattr(
        logical_views,
        "_get_logical_view_contract",
        lambda view_id: contract
        if view_id == contract.view_id
        else _registry_view(view_id),
    )


def _cohort(
    monkeypatch: pytest.MonkeyPatch,
    candidates: tuple[str, ...] = ("candidate-a",),
) -> ValidatedCohortView:
    rows = tuple(
        _record("S04", candidate=candidate, is_significant=True)
        for candidate in candidates
    )
    contract = _small_contract(
        "VALIDATED_COHORT_VIEW",
        source_count=len(rows),
        record_count=len(rows),
        identity_count=len(rows),
    )
    _install_contract(monkeypatch, contract)
    return build_validated_cohort_view(_physical_dataset("S04", rows))


def _assert_deeply_immutable(value: object) -> None:
    assert not isinstance(value, (dict, list, set))
    if dataclasses.is_dataclass(value):
        for field in dataclasses.fields(value):
            _assert_deeply_immutable(getattr(value, field.name))
    elif isinstance(value, tuple):
        for item in value:
            _assert_deeply_immutable(item)


def _assert_failure(
    code: A1FailureCode,
    function,
    *args: object,
) -> None:
    with pytest.raises(LogicalViewValidationError) as raised:
        function(*args)
    assert raised.value.failure_code is code


def _identity_for_scalar(value: object) -> str:
    contract = _registry_view("TEMPORAL_COHORT_LINEAGE_VIEW")
    return logical_views._view_identity(
        contract=contract,
        input_identities=(
            ("S02", "PHYSICAL_SOURCE", f"sha256:{_DIGEST_A}"),
            (
                "VALIDATED_COHORT_VIEW",
                "LOGICAL_VIEW",
                f"sha256:{_DIGEST_B}",
            ),
        ),
        field_names=("value",),
        records=((value,),),
    )


def _identity_preimage_for_scalar(value: object) -> dict[str, object]:
    contract = _registry_view(
        "TEMPORAL_COHORT_LINEAGE_VIEW"
    ).identity_contract
    return logical_views._build_logical_view_identity_preimage(
        contract=contract,
        view_id="TEMPORAL_COHORT_LINEAGE_VIEW",
        view_contract_version=1,
        input_identities=(
            ("S02", "PHYSICAL_SOURCE", f"sha256:{_DIGEST_A}"),
            (
                "VALIDATED_COHORT_VIEW",
                "LOGICAL_VIEW",
                f"sha256:{_DIGEST_B}",
            ),
        ),
        field_names=("value",),
        records=((value,),),
    )


def test_public_api_exists_with_distinct_immutable_result_types() -> None:
    assert callable(build_validated_cohort_view)
    assert callable(build_temporal_cohort_lineage_view)
    assert callable(build_temporal_cohort_parent_edge_view)
    assert ValidatedCohortView is not ValidatedLogicalView
    assert dataclasses.is_dataclass(ValidatedCohortView)
    assert dataclasses.is_dataclass(ValidatedLogicalView)
    assert ValidatedCohortView.__dataclass_params__.frozen
    assert ValidatedLogicalView.__dataclass_params__.frozen


@pytest.mark.parametrize(
    "invalid",
    [
        Path("artifact.csv"),
        b"raw",
        "raw",
        {"candidate": "candidate-a"},
        [("candidate-a",)],
        iter((("candidate-a",),)),
    ],
)
def test_cohort_rejects_every_unvalidated_input_type(invalid: object) -> None:
    with pytest.raises(TypeError):
        build_validated_cohort_view(invalid)


def test_cohort_rejects_validated_authority_before_physical_validation() -> None:
    authority = object.__new__(ValidatedAuthorityResult)
    with pytest.raises(TypeError):
        build_validated_cohort_view(authority)


def test_cohort_rejects_wrong_source(monkeypatch: pytest.MonkeyPatch) -> None:
    _install_contract(
        monkeypatch,
        _small_contract(
            "VALIDATED_COHORT_VIEW",
            source_count=1,
            record_count=1,
            identity_count=1,
        ),
    )
    _assert_failure(
        A1FailureCode.BINDING_FAILURE,
        build_validated_cohort_view,
        _physical_dataset("S02", (_record("S02"),)),
    )


def test_cohort_rejects_missing_required_field(monkeypatch: pytest.MonkeyPatch) -> None:
    contract = _small_contract(
        "VALIDATED_COHORT_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    source = _physical_dataset("S04", (_record("S04"),))
    source = forge_validated_physical_dataset(
        source,
        field_names=source.field_names[:-1],
        rows=(source.rows[0][:-1],),
    )
    _assert_failure(
        A1FailureCode.SCHEMA_FAILURE,
        build_validated_cohort_view,
        source,
    )


def test_cohort_uses_only_exact_boolean_filter_and_preserves_rows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    included = _record("S04", candidate="b", is_significant=True)
    excluded = _record(
        "S04",
        candidate="a",
        is_significant=False,
        p_value=0.0,
        adjusted_p_value=0.0,
        fdr_rank=1,
        effect_size=999.0,
    )
    contract = _small_contract(
        "VALIDATED_COHORT_VIEW",
        source_count=2,
        record_count=1,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    result = build_validated_cohort_view(
        _physical_dataset("S04", (included, excluded))
    )
    assert result.field_names == _field_names("S04")
    assert result.records == (included,)
    assert result.record_count == result.identity_count == 1


def test_cohort_ordering_is_input_order_invariant(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = (
        _record("S04", candidate="b"),
        _record("S04", candidate="a"),
    )
    contract = _small_contract(
        "VALIDATED_COHORT_VIEW",
        source_count=2,
        record_count=2,
        identity_count=2,
    )
    _install_contract(monkeypatch, contract)
    first = build_validated_cohort_view(_physical_dataset("S04", rows))
    second = build_validated_cohort_view(
        _physical_dataset("S04", tuple(reversed(rows)))
    )
    candidate_index = first.field_names.index("candidate")
    assert tuple(row[candidate_index] for row in first.records) == ("a", "b")
    assert first == second


def test_cohort_duplicate_candidate_fails_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rows = (_record("S04"), _record("S04"))
    contract = _small_contract(
        "VALIDATED_COHORT_VIEW",
        source_count=2,
        record_count=2,
        identity_count=2,
    )
    _install_contract(monkeypatch, contract)
    _assert_failure(
        A1FailureCode.CONFLICT_FAILURE,
        build_validated_cohort_view,
        _physical_dataset("S04", rows),
    )


def test_cohort_cardinality_and_identity_count_fail_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    contract = _small_contract(
        "VALIDATED_COHORT_VIEW",
        source_count=2,
        record_count=2,
        identity_count=2,
    )
    _install_contract(monkeypatch, contract)
    source = _physical_dataset(
        "S04",
        (
            _record("S04", candidate="selected", is_significant=True),
            _record("S04", candidate="excluded", is_significant=False),
        ),
    )
    _assert_failure(
        A1FailureCode.CARDINALITY_FAILURE,
        build_validated_cohort_view,
        source,
    )


def test_cohort_result_is_deeply_immutable_and_does_not_mutate_input(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    source = _physical_dataset("S04", (_record("S04"),))
    before = source
    result = _cohort(monkeypatch)
    _assert_deeply_immutable(result)
    with pytest.raises(FrozenInstanceError):
        result.record_count = 0
    assert source == before


def test_cohort_identity_and_metadata_are_registry_bound_and_deterministic(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    contract = _small_contract(
        "VALIDATED_COHORT_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    source = _physical_dataset("S04", (_record("S04"),))
    first = build_validated_cohort_view(source)
    second = build_validated_cohort_view(source)
    assert first.view_id == contract.view_id
    assert first.view_contract_version == contract.view_contract_version
    assert first.view_identity == second.view_identity
    assert first.view_identity.startswith("sha256:")
    assert first.input_identities == (
        ("S04", "PHYSICAL_SOURCE", f"sha256:{_DIGEST_A}"),
    )


def test_filter_value_is_controlled_by_injected_registry_contract(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    base = _small_contract(
        "VALIDATED_COHORT_VIEW",
        source_count=2,
        record_count=1,
        identity_count=1,
    )
    changed = replace(
        base,
        filter_contract=replace(base.filter_contract, value=False),
    )
    _install_contract(monkeypatch, changed)
    rows = (
        _record("S04", candidate="true", is_significant=True),
        _record("S04", candidate="false", is_significant=False),
    )
    result = build_validated_cohort_view(_physical_dataset("S04", rows))
    index = result.field_names.index("candidate")
    assert tuple(row[index] for row in result.records) == ("false",)


def test_lineage_requires_physical_s02_and_dedicated_cohort(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    source = _physical_dataset("S02", (_record("S02"),))
    contract = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    assert isinstance(build_temporal_cohort_lineage_view(source, cohort), ValidatedLogicalView)
    with pytest.raises(TypeError):
        build_temporal_cohort_lineage_view(source.rows, cohort)
    with pytest.raises(TypeError):
        build_temporal_cohort_lineage_view(source, object())


def test_lineage_rejects_wrong_source_and_generic_view(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    contract = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    _assert_failure(
        A1FailureCode.BINDING_FAILURE,
        build_temporal_cohort_lineage_view,
        _physical_dataset("S10", (_record("S10"),)),
        cohort,
    )
    generic = object.__new__(ValidatedLogicalView)
    with pytest.raises(TypeError):
        build_temporal_cohort_lineage_view(
            _physical_dataset("S02", (_record("S02"),)), generic
        )


def test_lineage_uses_exact_candidate_equality_and_preserves_left_rows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch, ("Candidate-A",))
    matching = _record("S02", candidate="Candidate-A", lineage_id="match")
    nonmatching = _record("S02", candidate="candidate-a", lineage_id="case")
    source = _physical_dataset("S02", (nonmatching, matching))
    contract = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=2,
        record_count=1,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    result = build_temporal_cohort_lineage_view(source, cohort)
    assert result.field_names == source.field_names
    assert result.records == (matching,)


def test_lineage_preserves_nulls_and_complete_registry_order(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch, ("a",))
    rows = (
        _record("S02", candidate="a", lineage_id="z", cluster_id="c"),
        _record("S02", candidate="a", lineage_id="b", cluster_id=None),
    )
    contract = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=2,
        record_count=2,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    result = build_temporal_cohort_lineage_view(
        _physical_dataset("S02", rows), cohort
    )
    cluster = result.field_names.index("cluster_id")
    assert tuple(row[cluster] for row in result.records) == (None, "c")


def test_lineage_rejects_missing_coverage_and_noncohort_output(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch, ("a", "b"))
    contract = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=2,
        record_count=2,
        identity_count=2,
    )
    _install_contract(monkeypatch, contract)
    source = _physical_dataset(
        "S02",
        (
            _record("S02", candidate="a", lineage_id="a"),
            _record("S02", candidate="outside", lineage_id="outside"),
        ),
    )
    _assert_failure(
        A1FailureCode.CARDINALITY_FAILURE,
        build_temporal_cohort_lineage_view,
        source,
        cohort,
    )


@pytest.mark.parametrize("conflict_kind", ["duplicate_key", "duplicate_row"])
def test_lineage_duplicate_and_conflicting_rows_fail_closed(
    monkeypatch: pytest.MonkeyPatch,
    conflict_kind: str,
) -> None:
    cohort = _cohort(monkeypatch)
    first = _record("S02", lineage_id="same")
    second = (
        _record("S02", lineage_id="same", relationship="different")
        if conflict_kind == "duplicate_key"
        else first
    )
    contract = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=2,
        record_count=2,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    _assert_failure(
        A1FailureCode.CONFLICT_FAILURE,
        build_temporal_cohort_lineage_view,
        _physical_dataset("S02", (first, second)),
        cohort,
    )


def test_lineage_order_is_input_invariant_and_registry_controlled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    rows = (
        _record("S02", lineage_id="b", canonical_pattern="b"),
        _record("S02", lineage_id="a", canonical_pattern="a"),
    )
    base = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=2,
        record_count=2,
        identity_count=1,
    )
    changed = replace(base, ordering=tuple(reversed(base.ordering)))
    _install_contract(monkeypatch, changed)
    first = build_temporal_cohort_lineage_view(
        _physical_dataset("S02", rows), cohort
    )
    second = build_temporal_cohort_lineage_view(
        _physical_dataset("S02", tuple(reversed(rows))), cohort
    )
    assert first == second


def test_lineage_output_and_inputs_are_deeply_immutable_and_unchanged(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    source = _physical_dataset("S02", (_record("S02"),))
    before = (source, cohort)
    contract = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    result = build_temporal_cohort_lineage_view(source, cohort)
    _assert_deeply_immutable(result)
    assert (source, cohort) == before


def test_parent_requires_s10_and_dedicated_cohort(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    contract = _small_contract(
        "TEMPORAL_COHORT_PARENT_EDGE_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
        per_identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    source = _physical_dataset("S10", (_record("S10"),))
    assert isinstance(build_temporal_cohort_parent_edge_view(source, cohort), ValidatedLogicalView)
    with pytest.raises(TypeError):
        build_temporal_cohort_parent_edge_view(source.rows, cohort)
    with pytest.raises(TypeError):
        build_temporal_cohort_parent_edge_view(source, object())


def test_parent_joins_only_on_child_and_keeps_noncohort_parent(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch, ("child",))
    kept = _record(
        "S10",
        child_candidate="child",
        parent_candidate="not-in-cohort",
    )
    excluded = _record(
        "S10",
        child_candidate="outside",
        parent_candidate="child",
    )
    contract = _small_contract(
        "TEMPORAL_COHORT_PARENT_EDGE_VIEW",
        source_count=2,
        record_count=1,
        identity_count=1,
        per_identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    result = build_temporal_cohort_parent_edge_view(
        _physical_dataset("S10", (excluded, kept)), cohort
    )
    assert result.field_names == _field_names("S10")
    assert result.records == (kept,)


def test_parent_requires_complete_child_coverage_and_per_child_count(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch, ("a", "b"))
    contract = _small_contract(
        "TEMPORAL_COHORT_PARENT_EDGE_VIEW",
        source_count=8,
        record_count=8,
        identity_count=2,
        per_identity_count=4,
    )
    _install_contract(monkeypatch, contract)
    source = _physical_dataset(
        "S10",
        tuple(
            _record(
                "S10",
                child_candidate=child,
                removed_property_name=family,
            )
            for child in ("a", "outside")
            for family in _FAMILIES[:4]
        ),
    )
    _assert_failure(
        A1FailureCode.CARDINALITY_FAILURE,
        build_temporal_cohort_parent_edge_view,
        source,
        cohort,
    )


@pytest.mark.parametrize(
    "changed",
    [
        {"parent_candidate": "different"},
        {"removed_property_value": "different"},
    ],
)
def test_parent_logical_key_excludes_parent_and_removed_value_but_rejects_conflict(
    monkeypatch: pytest.MonkeyPatch,
    changed: dict[str, object],
) -> None:
    cohort = _cohort(monkeypatch)
    first = _record("S10")
    second = _record("S10", **changed)
    contract = _small_contract(
        "TEMPORAL_COHORT_PARENT_EDGE_VIEW",
        source_count=2,
        record_count=2,
        identity_count=1,
        per_identity_count=2,
    )
    _install_contract(monkeypatch, contract)
    _assert_failure(
        A1FailureCode.CONFLICT_FAILURE,
        build_temporal_cohort_parent_edge_view,
        _physical_dataset("S10", (first, second)),
        cohort,
    )


def test_parent_uses_frozen_family_ordinals_and_rejects_unknown_family(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    rows = tuple(
        _record("S10", removed_property_name=family)
        for family in reversed(_FAMILIES)
    )
    contract = _small_contract(
        "TEMPORAL_COHORT_PARENT_EDGE_VIEW",
        source_count=7,
        record_count=7,
        identity_count=1,
        per_identity_count=7,
    )
    _install_contract(monkeypatch, contract)
    result = build_temporal_cohort_parent_edge_view(
        _physical_dataset("S10", rows), cohort
    )
    index = result.field_names.index("removed_property_name")
    assert tuple(row[index] for row in result.records) == _FAMILIES

    invalid = _physical_dataset(
        "S10", (_record("S10", removed_property_name="unknown"),)
    )
    invalid_contract = replace(
        contract,
        cardinality=replace(
            contract.cardinality,
            source_record_count=1,
            record_count=1,
            per_identity_count=1,
        ),
    )
    _install_contract(monkeypatch, invalid_contract)
    _assert_failure(
        A1FailureCode.VALUE_FAILURE,
        build_temporal_cohort_parent_edge_view,
        invalid,
        cohort,
    )


def test_parent_ordinal_mapping_is_registry_controlled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    rows = (
        _record("S10", removed_property_name="session"),
        _record("S10", removed_property_name="weekday"),
    )
    base = _small_contract(
        "TEMPORAL_COHORT_PARENT_EDGE_VIEW",
        source_count=2,
        record_count=2,
        identity_count=1,
        per_identity_count=2,
    )
    ordinal = next(
        term for term in base.ordering
        if term.mode is LogicalViewOrderingMode.ORDINAL_MAPPING
    )
    changed_ordinal = replace(
        ordinal,
        ordinal_mapping=(("weekday", 1), ("session", 2)),
    )
    changed = replace(
        base,
        ordering=tuple(
            changed_ordinal if term is ordinal else term
            for term in base.ordering
        ),
    )
    _install_contract(monkeypatch, changed)
    result = build_temporal_cohort_parent_edge_view(
        _physical_dataset("S10", rows), cohort
    )
    index = result.field_names.index("removed_property_name")
    assert tuple(row[index] for row in result.records) == ("weekday", "session")


def test_parent_result_is_input_order_invariant_immutable_and_deterministic(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    rows = (
        _record("S10", removed_property_name="session"),
        _record("S10", removed_property_name="weekday"),
    )
    contract = _small_contract(
        "TEMPORAL_COHORT_PARENT_EDGE_VIEW",
        source_count=2,
        record_count=2,
        identity_count=1,
        per_identity_count=2,
    )
    _install_contract(monkeypatch, contract)
    first = build_temporal_cohort_parent_edge_view(
        _physical_dataset("S10", rows), cohort
    )
    second = build_temporal_cohort_parent_edge_view(
        _physical_dataset("S10", tuple(reversed(rows))), cohort
    )
    assert first == second
    _assert_deeply_immutable(first)


def test_identity_preimage_uses_registry_input_order_and_kinds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    source = _physical_dataset("S02", (_record("S02"),))
    contract = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    result = build_temporal_cohort_lineage_view(source, cohort)
    assert result.input_identities == (
        ("S02", "PHYSICAL_SOURCE", f"sha256:{_DIGEST_A}"),
        (
            "VALIDATED_COHORT_VIEW",
            "LOGICAL_VIEW",
            cohort.view_identity,
        ),
    )


@pytest.mark.parametrize(
    ("left", "right"),
    [
        (1, 1.0),
        (0.0, -0.0),
        (True, 1),
        (None, "null"),
        ("1", 1),
        (
            ImmutableJSONObject(
                (("key", ImmutableJSONArray((1, 2))),)
            ),
            ImmutableJSONObject(
                (("key", ImmutableJSONArray((1, 3))),)
            ),
        ),
    ],
)
def test_tagged_scalar_identity_distinguishes_semantically_distinct_values(
    left: object,
    right: object,
) -> None:
    contract = _registry_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract
    left_preimage = logical_views._build_logical_view_identity_preimage(
        contract=contract,
        view_id="TEMPORAL_COHORT_LINEAGE_VIEW",
        view_contract_version=1,
        input_identities=(
            ("S02", "PHYSICAL_SOURCE", f"sha256:{_DIGEST_A}"),
            ("VALIDATED_COHORT_VIEW", "LOGICAL_VIEW", f"sha256:{_DIGEST_B}"),
        ),
        field_names=("value",),
        records=((left,),),
    )
    right_preimage = logical_views._build_logical_view_identity_preimage(
        contract=contract,
        view_id="TEMPORAL_COHORT_LINEAGE_VIEW",
        view_contract_version=1,
        input_identities=(
            ("S02", "PHYSICAL_SOURCE", f"sha256:{_DIGEST_A}"),
            ("VALIDATED_COHORT_VIEW", "LOGICAL_VIEW", f"sha256:{_DIGEST_B}"),
        ),
        field_names=("value",),
        records=((right,),),
    )
    assert left_preimage != right_preimage


def test_empty_immutable_json_object_and_array_have_distinct_view_identities() -> None:
    object_identity = _identity_for_scalar(ImmutableJSONObject(()))
    array_identity = _identity_for_scalar(ImmutableJSONArray(()))

    assert object_identity != array_identity


def test_immutable_json_object_and_pair_shaped_array_have_distinct_identities() -> None:
    object_value = ImmutableJSONObject((("a", 1),))
    pair_shaped_array = ImmutableJSONArray(
        (ImmutableJSONArray(("a", 1)),)
    )

    assert _identity_for_scalar(object_value) != _identity_for_scalar(
        pair_shaped_array
    )


def test_nested_immutable_json_container_kinds_affect_identity() -> None:
    nested_array = ImmutableJSONObject(
        (("items", ImmutableJSONArray(())),)
    )
    nested_object = ImmutableJSONObject(
        (("items", ImmutableJSONObject(())),)
    )

    first = _identity_for_scalar(nested_array)
    assert first == _identity_for_scalar(nested_array)
    assert first != _identity_for_scalar(nested_object)


def test_logical_view_accepts_committed_immutable_json_wrappers() -> None:
    object_value = ImmutableJSONObject(
        (("items", ImmutableJSONArray((ImmutableJSONObject(()),))),)
    )
    contract = _registry_view("TEMPORAL_COHORT_LINEAGE_VIEW")
    input_identities = (
        ("S02", "PHYSICAL_SOURCE", f"sha256:{_DIGEST_A}"),
        (
            "VALIDATED_COHORT_VIEW",
            "LOGICAL_VIEW",
            f"sha256:{_DIGEST_B}",
        ),
    )
    field_names = ("object_value", "array_value")
    records = ((object_value, ImmutableJSONArray(())),)
    result = ValidatedLogicalView(
        view_id=contract.view_id,
        view_contract_version=contract.view_contract_version,
        input_identities=input_identities,
        field_names=field_names,
        records=records,
        record_count=1,
        identity_count=1,
        view_identity=logical_views._view_identity(
            contract,
            input_identities,
            field_names,
            records,
        ),
    )

    assert result.records[0][0] is object_value
    _assert_deeply_immutable(result)


def test_plain_tuple_scalar_is_not_inferred_as_immutable_json() -> None:
    with pytest.raises(LogicalViewValidationError) as raised:
        logical_views._typed_scalar((("a", 1),))

    assert raised.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_immutable_json_object_entry_order_is_preserved_in_identity() -> None:
    value = ImmutableJSONObject((("beta", 2), ("alpha", 1)))
    preimage = _identity_preimage_for_scalar(value)
    output = preimage["output_payload"]
    assert isinstance(output, dict)
    rows = output["rows"]
    assert isinstance(rows, tuple)
    encoded = rows[0][0]
    assert encoded["type"] == "IMMUTABLE_JSON"
    assert encoded["value"]["type"] == "OBJECT"
    assert tuple(
        item["key"] for item in encoded["value"]["items"]
    ) == ("beta", "alpha")


def test_unknown_immutable_json_like_carrier_fails_closed() -> None:
    @dataclasses.dataclass(frozen=True)
    class UnknownImmutableCarrier:
        items: tuple[object, ...]

    with pytest.raises(LogicalViewValidationError) as raised:
        logical_views._typed_scalar(UnknownImmutableCarrier(()))

    assert raised.value.failure_code is A1FailureCode.VALUE_FAILURE


def test_logical_views_public_exports_are_exact() -> None:
    assert logical_views.__all__ == (
        "LogicalViewValidationError",
        "ValidatedCohortView",
        "ValidatedLogicalView",
        "build_validated_cohort_view",
        "build_temporal_cohort_lineage_view",
        "build_temporal_cohort_parent_edge_view",
    )


def test_cohort_identity_payload_is_ordered_identity_array() -> None:
    contract = _registry_view("VALIDATED_COHORT_VIEW").identity_contract
    preimage = logical_views._build_logical_view_identity_preimage(
        contract=contract,
        view_id="VALIDATED_COHORT_VIEW",
        view_contract_version=1,
        input_identities=(
            ("S04", "PHYSICAL_SOURCE", f"sha256:{_DIGEST_A}"),
        ),
        field_names=("candidate",),
        records=(("a",), ("b",)),
    )
    assert preimage["output_payload"] == {
        "payload_kind": "ORDERED_IDENTITY_ARRAY",
        "identity_field": "candidate",
        "items": (
            {"type": "UTF8_STRING", "value": "a"},
            {"type": "UTF8_STRING", "value": "b"},
        ),
    }


def test_complete_row_identity_payload_preserves_field_and_row_order() -> None:
    contract = _registry_view("TEMPORAL_COHORT_LINEAGE_VIEW").identity_contract
    preimage = logical_views._build_logical_view_identity_preimage(
        contract=contract,
        view_id="TEMPORAL_COHORT_LINEAGE_VIEW",
        view_contract_version=1,
        input_identities=(
            ("S02", "PHYSICAL_SOURCE", f"sha256:{_DIGEST_A}"),
            ("VALIDATED_COHORT_VIEW", "LOGICAL_VIEW", f"sha256:{_DIGEST_B}"),
        ),
        field_names=("candidate", "rank"),
        records=(("a", 1),),
    )
    assert preimage["output_payload"] == {
        "payload_kind": "ORDERED_COMPLETE_ROWS",
        "field_names": ("candidate", "rank"),
        "rows": ((
            {"type": "UTF8_STRING", "value": "a"},
            {"type": "INTEGER", "value": "1"},
        ),),
    }


def test_unsupported_identity_payload_mode_fails_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    contract = _small_contract(
        "VALIDATED_COHORT_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )
    identity = replace(
        contract.identity_contract,
        output_payload=LogicalViewIdentityPayload.ORDERED_COMPLETE_OUTPUT_ROWS,
        output_payload_fields=("payload_kind", "field_names", "rows"),
        output_payload_kind=LogicalViewOutputPayloadKind.ORDERED_COMPLETE_ROWS,
        output_identity_field=None,
        complete_row_field_names=_field_names("S04"),
        row_representation="ORDERED_ARRAY",
    )
    _install_contract(monkeypatch, replace(contract, identity_contract=identity))
    _assert_failure(
        A1FailureCode.SCHEMA_FAILURE,
        build_validated_cohort_view,
        _physical_dataset("S04", (_record("S04"),)),
    )


def test_lineage_rejects_candidate_identity_payload_mode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    contract = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )
    identity = replace(
        contract.identity_contract,
        output_payload=LogicalViewIdentityPayload.ORDERED_CANDIDATE_IDENTITIES,
        output_payload_fields=("payload_kind", "identity_field", "items"),
        output_payload_kind=LogicalViewOutputPayloadKind.ORDERED_IDENTITY_ARRAY,
        output_identity_field="candidate",
        complete_row_field_names=(),
        row_representation=None,
    )
    _install_contract(monkeypatch, replace(contract, identity_contract=identity))
    _assert_failure(
        A1FailureCode.SCHEMA_FAILURE,
        build_temporal_cohort_lineage_view,
        _physical_dataset("S02", (_record("S02"),)),
        cohort,
    )


def test_lineage_rejects_complete_row_field_order_mismatch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    contract = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )
    fields = contract.identity_contract.complete_row_field_names
    wrong_order = (fields[1], fields[0], *fields[2:])
    identity = replace(
        contract.identity_contract,
        complete_row_field_names=wrong_order,
    )
    _install_contract(monkeypatch, replace(contract, identity_contract=identity))
    _assert_failure(
        A1FailureCode.SCHEMA_FAILURE,
        build_temporal_cohort_lineage_view,
        _physical_dataset("S02", (_record("S02"),)),
        cohort,
    )


def test_parent_edge_rejects_complete_row_field_order_mismatch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    contract = _small_contract(
        "TEMPORAL_COHORT_PARENT_EDGE_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
        per_identity_count=1,
    )
    fields = contract.identity_contract.complete_row_field_names
    wrong_order = (fields[1], fields[0], *fields[2:])
    identity = replace(
        contract.identity_contract,
        complete_row_field_names=wrong_order,
    )
    _install_contract(monkeypatch, replace(contract, identity_contract=identity))
    _assert_failure(
        A1FailureCode.SCHEMA_FAILURE,
        build_temporal_cohort_parent_edge_view,
        _physical_dataset("S10", (_record("S10"),)),
        cohort,
    )


def test_provenance_identity_mismatch_fails_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    contract = _small_contract(
        "VALIDATED_COHORT_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    source = forge_validated_physical_dataset(
        _physical_dataset("S04", (_record("S04"),)),
        sha256="not-a-digest",
    )
    _assert_failure(
        A1FailureCode.PROVENANCE_FAILURE,
        build_validated_cohort_view,
        source,
    )


def test_operational_paths_are_absent_from_result_and_identity_contract() -> None:
    for result_type in (ValidatedCohortView, ValidatedLogicalView):
        assert "path" not in {field.name for field in dataclasses.fields(result_type)}
    for contract in get_logical_views():
        assert contract.identity_contract.exclude_operational_paths


def test_logical_view_module_has_no_forbidden_dependencies_or_embedded_rule_table() -> None:
    source = inspect.getsource(logical_views)
    tree = ast.parse(source)
    imported = {
        alias.name.split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    }
    imported.update(
        node.module.split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module
    )
    assert imported.isdisjoint(
        {
            "pathlib",
            "os",
            "csv",
            "pandas",
            "publication",
            "reconciliation",
            "runtime_observations",
            "external_release_evidence",
        }
    )
    assigned_names = {
        target.id
        for node in ast.walk(tree)
        if isinstance(node, (ast.Assign, ast.AnnAssign))
        for target in (
            node.targets if isinstance(node, ast.Assign) else (node.target,)
        )
        if isinstance(target, ast.Name)
    }
    assert not any("SOURCE_RULE" in name or "VIEW_RULE" in name for name in assigned_names)


def test_registry_lookup_boundary_is_used_once_per_build(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[str] = []
    contract = _small_contract(
        "VALIDATED_COHORT_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )

    def lookup(view_id: str):
        calls.append(view_id)
        return contract

    monkeypatch.setattr(logical_views, "_get_logical_view_contract", lookup)
    build_validated_cohort_view(
        _physical_dataset("S04", (_record("S04"),))
    )
    assert calls == [
        "VALIDATED_COHORT_VIEW",
        "VALIDATED_COHORT_VIEW",
    ]


def test_join_membership_uses_bounded_index_operations(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cohort = _cohort(monkeypatch)
    source = _physical_dataset("S02", (_record("S02"),))
    contract = _small_contract(
        "TEMPORAL_COHORT_LINEAGE_VIEW",
        source_count=1,
        record_count=1,
        identity_count=1,
    )
    _install_contract(monkeypatch, contract)
    operations: list[str] = []
    monkeypatch.setattr(
        logical_views,
        "_build_membership_index",
        lambda values: operations.append("index") or frozenset(values),
    )
    build_temporal_cohort_lineage_view(source, cohort)
    assert operations == ["index"]


def test_failure_exception_is_narrow_and_carries_existing_code() -> None:
    error = LogicalViewValidationError(
        "failure",
        failure_code=A1FailureCode.BINDING_FAILURE,
    )
    assert isinstance(error, ValueError)
    assert error.failure_code is A1FailureCode.BINDING_FAILURE


def test_frozen_production_cardinalities_remain_exact() -> None:
    cohort = _registry_view("VALIDATED_COHORT_VIEW").cardinality
    lineage = _registry_view("TEMPORAL_COHORT_LINEAGE_VIEW").cardinality
    parent = _registry_view("TEMPORAL_COHORT_PARENT_EDGE_VIEW").cardinality
    assert (cohort.source_record_count, cohort.record_count, cohort.identity_count) == (
        1125,
        374,
        374,
    )
    assert (lineage.source_record_count, lineage.record_count, lineage.identity_count) == (
        6130,
        2479,
        374,
    )
    assert (
        parent.source_record_count,
        parent.record_count,
        parent.identity_count,
        parent.per_identity_count,
    ) == (4500, 1496, 374, 4)
