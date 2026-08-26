import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "36-generation-3-external-transaction-cost-authority-availability-adjudication.json"
)


def _load(path: Path) -> dict:
    assert path.exists(), f"missing required artifact: {path}"
    return json.loads(path.read_text())


def test_external_transaction_cost_authority_availability_adjudication_exists() -> None:
    assert PATH.exists()


def test_adjudication_binds_exact_frozen_predecessors() -> None:
    d = _load(PATH)

    assert (
        d["source_external_microstructure_cost_authority_identity"]
        == "sha256:46693198c44c960bee798606b4347b6db8fc2e669b43eb023e308af6eb3f8709"
    )
    assert (
        d["source_explicit_execution_value_resolution_closure_identity"]
        == "sha256:df4a12e333181db3a7629c0b368b4049a9e62b0868c040214c67cf6e73b56bdd"
    )


def test_exact_transaction_cost_execution_field_is_adjudicated() -> None:
    d = _load(PATH)

    assert d["execution_field"] == (
        "cost_accounting_transaction_cost_authority"
    )
    assert d["authority_class"] == (
        "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY"
    )


def test_required_transaction_cost_components_are_exact() -> None:
    d = _load(PATH)

    assert d["required_cost_components"] == [
        "spread",
        "commission",
        "slippage",
        "financing",
    ]


def test_no_repository_native_transaction_cost_authority_exists() -> None:
    d = _load(PATH)

    assert d["repository_native_authority_available"] is False
    assert d["repository_native_authority_sufficient"] is False
    assert d["repository_native_resolution_status"] == (
        "NO_ADMISSIBLE_AUTHORITY"
    )


def test_prior_generation_cost_material_is_reference_only() -> None:
    d = _load(PATH)

    assert d["generation1_cost_authority_available"] is False
    assert d["generation2_cost_authority_available"] is False
    assert d["prior_generation_cost_material_authoritative_for_g3"] is False


def test_implementation_cost_defaults_are_not_authority() -> None:
    d = _load(PATH)

    assert d["implementation_defaults_used_as_authority"] is False
    assert d["implementation_zero_cost_default_authoritative"] is False
    assert d["implicit_zero_cost_assumption_allowed"] is False


def test_external_authority_has_not_yet_been_identified() -> None:
    d = _load(PATH)

    assert d["external_authority_identified"] is False
    assert d["external_source_identity"] is None
    assert d["external_authority_evidence_identity"] is None
    assert d["external_authority_resolution_status"] == (
        "EXTERNAL_AUTHORITY_REQUIRED_NOT_YET_IDENTIFIED"
    )


def test_no_transaction_cost_value_is_selected() -> None:
    d = _load(PATH)

    assert d["transaction_cost_value_selected"] is False
    assert d["transaction_cost_value_frozen"] is False
    assert d["selected_cost_model"] is None
    assert d["selected_cost_values"] is None


def test_result_dependent_cost_selection_is_prohibited() -> None:
    d = _load(PATH)

    assert d["historical_outcome_evidence_used"] is False
    assert d["parameter_search_used"] is False
    assert d["profitability_conditioned_cost_selection_allowed"] is False
    assert d["maximum_profitable_cost_search_allowed"] is False


def test_external_authority_requirements_remain_binding() -> None:
    d = _load(PATH)

    assert d["external_source_required"] is True
    assert d["source_identity_required"] is True
    assert d["source_provenance_required"] is True
    assert d["instrument_identity_required"] is True
    assert d["venue_or_execution_context_required"] is True
    assert d["timestamp_or_effective_period_required"] is True
    assert d["cost_unit_definition_required"] is True
    assert d["execution_accounting_mapping_required"] is True


def test_cost_authority_must_precede_historical_evaluation() -> None:
    d = _load(PATH)

    assert d["pre_evaluation_freeze_required"] is True
    assert d["post_outcome_cost_authority_creation_allowed"] is False
    assert d["post_outcome_cost_value_selection_allowed"] is False


def test_all_three_execution_blockers_remain_explicit() -> None:
    d = _load(PATH)

    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["remaining_unresolved_execution_fields"] == [
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]


def test_transaction_cost_blocker_is_scientifically_blocked() -> None:
    d = _load(PATH)

    assert d["cost_authority_terminal_state"] == (
        "SCIENTIFICALLY_BLOCKED_PENDING_EXTERNAL_AUTHORITY"
    )
    assert d["cost_authority_resolution_complete"] is True
    assert d["cost_authority_numerically_resolved"] is False


def test_execution_and_historical_evaluation_remain_fail_closed() -> None:
    d = _load(PATH)

    assert d["validation_mode"] == "FAIL_CLOSED"
    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["direction_dependent_execution_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
