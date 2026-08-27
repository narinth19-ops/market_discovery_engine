import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "43-generation-3-external-transaction-cost-evidence-availability-adjudication.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_external_transaction_cost_evidence_availability_adjudication_exists() -> None:
    assert PATH.exists()


def test_adjudication_binds_exact_m42_contract() -> None:
    d = _load()

    assert (
        d["source_external_transaction_cost_evidence_intake_contract_identity"]
        == "sha256:7df412541f9281ee93ac6007f24c65bff0ac88ae95ef2c125e93ab76335a21b8"
    )


def test_exact_execution_field_is_governed() -> None:
    d = _load()

    assert (
        d["execution_field"]
        == "cost_accounting_transaction_cost_authority"
    )


def test_external_evidence_is_required() -> None:
    d = _load()

    assert d["external_evidence_required"] is True
    assert d["external_evidence_intake_required"] is True


def test_no_external_evidence_package_has_been_submitted() -> None:
    d = _load()

    assert d["submitted_external_evidence_package"] is None
    assert d["external_evidence_package_available"] is False


def test_no_external_evidence_identity_has_been_validated() -> None:
    d = _load()

    assert d["validated_external_evidence_identity"] is None
    assert d["external_evidence_validated"] is False


def test_repository_native_evidence_remains_insufficient() -> None:
    d = _load()

    assert d["repository_native_evidence_sufficient"] is False
    assert d["repository_native_evidence_exhausted"] is True


def test_availability_status_is_explicitly_blocked() -> None:
    d = _load()

    assert (
        d["external_evidence_availability_status"]
        == "NO_EXTERNAL_EVIDENCE_PACKAGE_AVAILABLE"
    )
    assert (
        d["terminal_state"]
        == "EXTERNAL_EVIDENCE_ACQUISITION_REQUIRED"
    )


def test_required_cost_components_remain_exact() -> None:
    d = _load()

    assert d["required_cost_components"] == [
        "spread",
        "commission",
        "slippage",
        "financing",
    ]


def test_source_hierarchy_remains_frozen() -> None:
    d = _load()

    assert d["source_preference_order"] == [
        "PRIMARY_EXECUTION_VENUE_OR_BROKER_OFFICIAL_SPECIFICATION",
        "PRIMARY_EXECUTION_VENUE_OR_BROKER_MACHINE_READABLE_FEED",
        "REGULATED_OR_INSTITUTIONAL_MARKET_DATA_SOURCE",
        "INDEPENDENT_DOCUMENTED_MICROSTRUCTURE_SOURCE",
    ]


def test_no_external_source_is_selected() -> None:
    d = _load()

    assert d["selected_external_source"] is None
    assert d["selected_external_source_identity"] is None


def test_no_transaction_cost_model_or_values_are_selected() -> None:
    d = _load()

    assert d["selected_cost_model"] is None
    assert d["selected_cost_values"] is None
    assert d["transaction_cost_value_selected"] is False
    assert d["transaction_cost_value_frozen"] is False
    assert d["transaction_cost_authority_numerically_resolved"] is False


def test_actual_evidence_still_requires_validation_and_freeze() -> None:
    d = _load()

    assert d["actual_evidence_validation_required"] is True
    assert d["actual_evidence_identity_freeze_required"] is True
    assert d["numerical_sufficiency_adjudication_required"] is True
    assert (
        d["transaction_cost_blocker_resolution_requires_later_milestone"]
        is True
    )


def test_missing_evidence_remains_fail_closed() -> None:
    d = _load()

    assert d["missing_required_evidence_behavior"] == "FAIL_CLOSED"
    assert d["partial_evidence_may_authorize_cost_resolution"] is False


def test_no_substitute_authority_is_allowed() -> None:
    d = _load()

    assert d["generation1_cost_authority_may_substitute"] is False
    assert d["generation2_cost_authority_may_substitute"] is False
    assert d["implementation_defaults_may_substitute"] is False
    assert d["implicit_zero_cost_substitution_allowed"] is False


def test_result_dependent_cost_creation_remains_prohibited() -> None:
    d = _load()

    assert d["historical_outcome_evidence_may_create_cost_authority"] is False
    assert d["profitability_conditioned_source_selection_allowed"] is False
    assert d["maximum_profitable_cost_search_allowed"] is False
    assert d["parameter_search_used"] is False


def test_exact_three_execution_blockers_remain() -> None:
    d = _load()

    assert d["remaining_unresolved_execution_fields"] == [
        "position_sizing_magnitude",
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["remaining_unresolved_execution_field_count"] == 3


def test_other_two_execution_blockers_remain_outside_m43_scope() -> None:
    d = _load()

    assert d["position_sizing_magnitude_resolved_by_this_adjudication"] is False
    assert (
        d["timeout_maximum_holding_horizon_resolved_by_this_adjudication"]
        is False
    )


def test_execution_remains_unauthorized() -> None:
    d = _load()

    assert d["execution_assignment_authorized"] is False
    assert d["direction_dependent_execution_authorized"] is False
    assert d["generation3_execution_authorized"] is False


def test_historical_evaluation_remains_unauthorized() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"


def test_validation_remains_fail_closed() -> None:
    d = _load()

    assert d["validation_mode"] == "FAIL_CLOSED"
