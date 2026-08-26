import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "37-generation-3-transaction-cost-authority-resolution-closure.json"
)

M26_ID = (
    "sha256:46693198c44c960bee798606b4347b6db8fc2e669b43eb023e308af6eb3f8709"
)
M35_ID = (
    "sha256:df4a12e333181db3a7629c0b368b4049a9e62b0868c040214c67cf6e73b56bdd"
)
M36_ID = (
    "sha256:0cd576dfc0f5824a437799fd8e4da35ae3ff4a3a37cbc0b807d06519cab88d27"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_transaction_cost_authority_resolution_closure_exists() -> None:
    assert PATH.exists()


def test_closure_binds_exact_frozen_predecessors() -> None:
    d = _load()

    assert d["source_external_microstructure_cost_authority_identity"] == M26_ID
    assert (
        d["source_explicit_execution_value_resolution_closure_identity"]
        == M35_ID
    )
    assert (
        d[
            "source_transaction_cost_authority_availability_adjudication_identity"
        ]
        == M36_ID
    )


def test_exact_transaction_cost_field_is_closed() -> None:
    d = _load()

    assert (
        d["execution_field"]
        == "cost_accounting_transaction_cost_authority"
    )
    assert d["authority_class"] == (
        "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY"
    )


def test_resolution_process_is_complete_but_not_numerically_resolved() -> None:
    d = _load()

    assert d["cost_authority_resolution_complete"] is True
    assert d["cost_authority_numerically_resolved"] is False
    assert (
        d["resolution_closure_status"]
        == "CLOSED_FAIL_CLOSED_PENDING_EXTERNAL_AUTHORITY"
    )
    assert (
        d["terminal_state"]
        == "SCIENTIFICALLY_BLOCKED_PENDING_EXTERNAL_AUTHORITY"
    )


def test_external_authority_remains_unidentified() -> None:
    d = _load()

    assert d["external_source_required"] is True
    assert d["external_authority_identified"] is False
    assert d["external_source_identity"] is None
    assert d["external_authority_evidence_identity"] is None
    assert (
        d["external_authority_resolution_status"]
        == "EXTERNAL_AUTHORITY_REQUIRED_NOT_YET_IDENTIFIED"
    )


def test_no_repository_native_authority_can_resolve_costs() -> None:
    d = _load()

    assert d["repository_native_authority_available"] is False
    assert d["repository_native_authority_sufficient"] is False
    assert (
        d["repository_native_resolution_status"]
        == "NO_ADMISSIBLE_AUTHORITY"
    )


def test_prior_generations_and_defaults_remain_non_authoritative() -> None:
    d = _load()

    assert d["generation1_cost_authority_available"] is False
    assert d["generation2_cost_authority_available"] is False
    assert (
        d["prior_generation_cost_material_authoritative_for_g3"]
        is False
    )
    assert d["implementation_defaults_used_as_authority"] is False
    assert d["implementation_zero_cost_default_authoritative"] is False
    assert d["implicit_zero_cost_assumption_allowed"] is False


def test_no_transaction_cost_model_or_values_are_selected() -> None:
    d = _load()

    assert d["selected_cost_model"] is None
    assert d["selected_cost_values"] is None
    assert d["transaction_cost_value_selected"] is False
    assert d["transaction_cost_value_frozen"] is False


def test_required_cost_components_remain_exact() -> None:
    d = _load()

    assert d["required_cost_components"] == [
        "spread",
        "commission",
        "slippage",
        "financing",
    ]


def test_external_authority_contract_requirements_remain_binding() -> None:
    d = _load()

    assert d["source_identity_required"] is True
    assert d["source_provenance_required"] is True
    assert d["instrument_identity_required"] is True
    assert d["venue_or_execution_context_required"] is True
    assert d["timestamp_or_effective_period_required"] is True
    assert d["cost_unit_definition_required"] is True
    assert d["execution_accounting_mapping_required"] is True
    assert d["pre_evaluation_freeze_required"] is True


def test_result_dependent_cost_resolution_remains_prohibited() -> None:
    d = _load()

    assert d["historical_outcome_evidence_used"] is False
    assert d["parameter_search_used"] is False
    assert d["maximum_profitable_cost_search_allowed"] is False
    assert d["profitability_conditioned_cost_selection_allowed"] is False
    assert d["post_outcome_cost_authority_creation_allowed"] is False
    assert d["post_outcome_cost_value_selection_allowed"] is False


def test_all_three_execution_blockers_remain_explicit() -> None:
    d = _load()

    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["remaining_unresolved_execution_fields"] == [
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False


def test_transaction_cost_blocker_is_closed_as_scientifically_blocked() -> None:
    d = _load()

    assert d["transaction_cost_resolution_adjudicated"] is True
    assert d["further_repository_native_adjudication_available"] is False
    assert d["new_external_authority_required_to_proceed"] is True


def test_direction_dependent_execution_remains_separate() -> None:
    d = _load()

    assert d["direction_dependent_execution_authorized"] is False
    assert (
        d["direction_dependent_execution_resolution"]
        == "REQUIRES_RESOLVED_DIRECTION_FIRST"
    )


def test_execution_and_historical_evaluation_remain_fail_closed() -> None:
    d = _load()

    assert d["validation_mode"] == "FAIL_CLOSED"
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
