import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "38-generation-3-execution-resolution-terminal-closure.json"
)

M35_IDENTITY = (
    "sha256:df4a12e333181db3a7629c0b368b4049a9e62b0868c040214c67cf6e73b56bdd"
)
M36_IDENTITY = (
    "sha256:0cd576dfc0f5824a437799fd8e4da35ae3ff4a3a37cbc0b807d06519cab88d27"
)
M37_IDENTITY = (
    "sha256:c2c6028b0f02033670fd7e9f5cba0d12b27fb05f525af17ba6ef2b972c79575b"
)

EXPECTED_BLOCKERS = [
    "position_sizing_magnitude",
    "timeout_maximum_holding_horizon",
    "cost_accounting_transaction_cost_authority",
]


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_execution_resolution_terminal_closure_exists() -> None:
    assert PATH.exists()


def test_terminal_closure_binds_exact_frozen_predecessors() -> None:
    d = _load()

    assert (
        d["source_explicit_execution_value_resolution_closure_identity"]
        == M35_IDENTITY
    )
    assert (
        d["source_transaction_cost_authority_availability_adjudication_identity"]
        == M36_IDENTITY
    )
    assert (
        d["source_transaction_cost_authority_resolution_closure_identity"]
        == M37_IDENTITY
    )


def test_feature_is_closed_as_scientifically_blocked() -> None:
    d = _load()

    assert d["feature"] == "GENERATION3_EXECUTION_RESOLUTION"
    assert d["feature_resolution_complete"] is True
    assert d["feature_numerically_resolved"] is False
    assert d["terminal_state"] == "SCIENTIFICALLY_BLOCKED"
    assert d["closure_status"] == (
        "CLOSED_FAIL_CLOSED_PENDING_NEW_EXTERNAL_OR_EX_ANTE_AUTHORITY"
    )


def test_exact_three_execution_blockers_remain() -> None:
    d = _load()

    assert d["remaining_unresolved_execution_field_count"] == 3
    assert d["remaining_unresolved_execution_fields"] == EXPECTED_BLOCKERS
    assert d["all_execution_fields_resolved"] is False
    assert d["all_execution_values_frozen"] is False


def test_position_sizing_blocker_is_terminally_adjudicated() -> None:
    d = _load()

    records = {
        r["execution_field"]: r
        for r in d["terminal_blocker_records"]
    }

    r = records["position_sizing_magnitude"]

    assert r["resolution_status"] == "SCIENTIFICALLY_BLOCKED"
    assert r["selected_value"] is None
    assert r["value_frozen"] is False
    assert r["missing_authority"] == (
        "EXPLICIT_EX_ANTE_OWNER_OR_EXTERNAL_CAPITAL_SCALE_POLICY"
    )


def test_timeout_blocker_is_terminally_adjudicated() -> None:
    d = _load()

    records = {
        r["execution_field"]: r
        for r in d["terminal_blocker_records"]
    }

    r = records["timeout_maximum_holding_horizon"]

    assert r["resolution_status"] == "SCIENTIFICALLY_BLOCKED"
    assert r["selected_value"] is None
    assert r["value_frozen"] is False
    assert r["missing_authority"] == (
        "GENERATION3_NATIVE_MECHANISTIC_OR_EXTERNAL_TEMPORAL_POLICY"
    )


def test_transaction_cost_blocker_is_terminally_adjudicated() -> None:
    d = _load()

    records = {
        r["execution_field"]: r
        for r in d["terminal_blocker_records"]
    }

    r = records["cost_accounting_transaction_cost_authority"]

    assert r["resolution_status"] == (
        "SCIENTIFICALLY_BLOCKED_PENDING_EXTERNAL_AUTHORITY"
    )
    assert r["selected_value"] is None
    assert r["value_frozen"] is False
    assert r["missing_authority"] == (
        "EXTERNAL_MARKET_MICROSTRUCTURE_AUTHORITY"
    )


def test_no_repository_native_resolution_remains_available() -> None:
    d = _load()

    assert d["further_repository_native_adjudication_available"] is False
    assert d["repository_native_authority_sufficient"] is False
    assert d["repository_native_resolution_exhausted"] is True


def test_no_numerical_values_were_fabricated() -> None:
    d = _load()

    assert d["numerical_values_selected_by_terminal_closure"] == 0
    assert d["numerical_values_frozen_by_terminal_closure"] == 0

    for record in d["terminal_blocker_records"]:
        assert record["selected_value"] is None
        assert record["value_frozen"] is False


def test_prior_generation_values_remain_non_authoritative() -> None:
    d = _load()

    assert d["generation1_execution_precedent_used_as_authority"] is False
    assert d["generation2_execution_precedent_used_as_authority"] is False
    assert d["prior_generation_cost_material_authoritative_for_g3"] is False


def test_implementation_defaults_remain_non_authoritative() -> None:
    d = _load()

    assert d["implementation_defaults_used_as_authority"] is False
    assert d["implicit_zero_cost_assumption_allowed"] is False


def test_historical_outcome_authority_remains_prohibited() -> None:
    d = _load()

    assert d["historical_outcome_evidence_used"] is False
    assert d["parameter_search_used"] is False
    assert d["profitability_conditioned_selection_allowed"] is False
    assert d["post_outcome_authority_creation_allowed"] is False


def test_terminal_closure_does_not_authorize_execution() -> None:
    d = _load()

    assert d["execution_assignment_authorized"] is False
    assert d["generation3_execution_authorized"] is False
    assert d["direction_dependent_execution_authorized"] is False


def test_historical_evaluation_remains_unauthorized() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_optimization"] == "NOT_AUTHORIZED"


def test_validation_remains_fail_closed() -> None:
    d = _load()

    assert d["validation_mode"] == "FAIL_CLOSED"
