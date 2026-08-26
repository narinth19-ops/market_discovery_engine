from __future__ import annotations

import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "35-generation-3-explicit-execution-value-resolution-closure.json"
)
EXPECTED_IDENTITIES = {
    "source_numerical_authority_adjudication_identity": (
        "sha256:e7f70264c94f25b3d71471fe7b6646dd696e9da151e86a11b6d0a95282d019bb"
    ),
    "source_native_numerical_authority_creation_contract_identity": (
        "sha256:f984826b9769d121250f613880366316cc405693e315747986eb3759b362fa6c"
    ),
    "source_native_scale_authority_adjudication_identity": (
        "sha256:ab6f5928e15d169be71e6bab4871ca595d3c4b9d00e92257fba2c387777950fe"
    ),
    "source_native_temporal_authority_adjudication_identity": (
        "sha256:423ead3057ed15535129ba762ab123efb32a9e9afe384f5fb529ee2d0f5a4f50"
    ),
}


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def _records(document: dict) -> dict[str, dict]:
    records = document["explicit_execution_value_records"]
    assert len(records) == 2
    return {record["execution_field"]: record for record in records}


def test_m35_exists_binds_all_terminal_predecessors_and_identity() -> None:
    document = _load()
    for field_name, identity in EXPECTED_IDENTITIES.items():
        assert document[field_name] == identity
    expected = document.pop("execution_value_resolution_closure_identity")
    payload = json.dumps(document, sort_keys=True, separators=(",", ":")).encode()
    assert expected == "sha256:" + hashlib.sha256(payload).hexdigest()


def test_m35_terminal_state_is_scientifically_blocked() -> None:
    document = _load()
    assert document["feature"] == "GENERATION3_EXPLICIT_EXECUTION_VALUE_RESOLUTION"
    assert document["terminal_state"] == "SCIENTIFICALLY_BLOCKED"
    assert document["closure_status"] == "CLOSED_FAIL_CLOSED_PENDING_NEW_AUTHORITY"
    assert document["further_repository_native_adjudication_available"] is False


def test_both_explicit_values_are_individually_blocked_and_unselected() -> None:
    records = _records(_load())
    assert set(records) == {
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
    }
    for record in records.values():
        assert record["resolution_status"] == "SCIENTIFICALLY_BLOCKED"
        assert record["selected_value"] is None
        assert record["value_frozen"] is False
        assert record["value_freeze_authorized"] is False


def test_m35_names_field_specific_missing_authority() -> None:
    records = _records(_load())
    assert records["position_sizing_magnitude"]["missing_authority"] == (
        "EXPLICIT_EX_ANTE_OWNER_OR_EXTERNAL_CAPITAL_SCALE_POLICY"
    )
    assert records["timeout_maximum_holding_horizon"]["missing_authority"] == (
        "GENERATION3_NATIVE_MECHANISTIC_OR_EXTERNAL_TEMPORAL_POLICY"
    )


def test_prior_values_defaults_outcomes_and_search_cannot_reopen_resolution() -> None:
    document = _load()
    assert document["generation2_target_risk_fraction_authoritative_for_g3"] is False
    assert document["generation1_timeout_horizon_authoritative_for_g3"] is False
    assert document["implementation_defaults_may_fill_blocked_values"] is False
    assert document["historical_outcomes_may_fill_blocked_values"] is False
    assert document["parameter_search_may_fill_blocked_values"] is False
    assert document["blocked_value_substitution_disposition"] == "REJECT"


def test_exact_three_execution_fields_remain_unresolved() -> None:
    document = _load()
    assert document["remaining_unresolved_execution_fields"] == [
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert document["remaining_unresolved_execution_field_count"] == 3
    assert document["all_execution_fields_resolved"] is False


def test_cost_and_direction_boundaries_remain_separate() -> None:
    document = _load()
    assert document["cost_accounting_authority_class"] == (
        "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY"
    )
    assert document["cost_accounting_resolution_status"] == "UNRESOLVED"
    assert document["direction_dependent_execution_authorized"] is False
    assert document["direction_dependent_execution_resolution"] == (
        "REQUIRES_RESOLVED_DIRECTION_FIRST"
    )


def test_execution_and_historical_evaluation_remain_fail_closed() -> None:
    document = _load()
    assert document["execution_assignment_authorized"] is False
    assert document["generation3_execution_authorized"] is False
    assert document["historical_evaluation_authorized"] is False
    assert document["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert document["generation3_optimization"] == "NOT_AUTHORIZED"
    assert document["validation_mode"] == "FAIL_CLOSED"


def test_no_numerical_values_are_frozen_by_feature() -> None:
    document = _load()
    assert document["numerical_values_frozen_by_feature"] == 0
    assert document["explicit_execution_value_resolution_complete"] is True
    assert document["completion_semantics"] == (
        "BOTH_FIELDS_DETERMINISTICALLY_ADJUDICATED_BLOCKED_NOT_NUMERICALLY_RESOLVED"
    )
