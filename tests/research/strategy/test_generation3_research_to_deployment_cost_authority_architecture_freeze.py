import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "55-generation-3-research-to-deployment-cost-authority-architecture-freeze.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_m55_exists() -> None:
    assert PATH.exists()


def test_identity_is_canonical() -> None:
    d = _load()
    claimed = d.pop("research_to_deployment_cost_authority_architecture_freeze_identity")
    payload = json.dumps(d, sort_keys=True, separators=(",", ":")).encode()
    assert claimed == f"sha256:{hashlib.sha256(payload).hexdigest()}"


def test_m55_binds_and_preserves_m54() -> None:
    d = _load()
    assert d["source_external_transaction_cost_evidence_intake_execution_preflight_identity"] == "sha256:b9c26cbcb0d72bd6c9aa6ecb4c2b856eb7697d39fcf0507600663b49d58d8f25"
    assert d["m54_valid_and_immutable"] is True


def test_owner_architecture_sequence_is_exact() -> None:
    assert _load()["owner_architecture_sequence"] == [
        "EDGE",
        "STRATEGY",
        "COST_ROBUSTNESS",
        "VALIDATED_STRATEGY",
        "BROKER_SELECTION",
        "LIVE_SYSTEM",
    ]


def test_research_and_deployment_authorities_are_separated() -> None:
    d = _load()["authority_layers"]
    assert d["primary_research"] == "ONE_PREREGISTERED_BROKER_INDEPENDENT_EXECUTION_COST_SPECIFICATION"
    assert d["robustness"] == "SEPARATE_PREREGISTERED_COST_SENSITIVITY_OR_TOLERANCE_EXPERIMENT"
    assert d["deployment"] == "POST_VALIDATION_BROKER_SELECTION_AND_LIVE_EXECUTION_VALIDATION"
    assert d["primary_research_cost_is_live_broker_claim"] is False
    assert d["robustness_results_may_retroactively_select_primary_cost"] is False


def test_broker_independence_and_no_broker_selection_to_unblock() -> None:
    d = _load()
    assert d["generation3_strategy_research_broker_independent"] is True
    assert d["broker_selection_required_before_primary_research_cost_freeze"] is False
    assert d["broker_may_be_selected_merely_to_unblock_research"] is False
    assert d["broker_selection_stage"] == "AFTER_VALIDATED_STRATEGY"


def test_primary_cost_must_be_ex_ante_and_outcome_independent() -> None:
    d = _load()
    assert d["primary_research_cost_specification_required"] is True
    assert d["primary_research_cost_numerically_selected"] is False
    assert d["historical_outcomes_may_select_primary_cost"] is False
    assert d["primary_cost_optimization_allowed"] is False


def test_robustness_is_separate_and_cannot_authorize_primary() -> None:
    d = _load()
    assert d["cost_robustness_experiment_required_separate_preregistration"] is True
    assert d["cost_robustness_parameter_grid_selected"] is False
    assert d["robustness_experiment_may_supply_primary_authority"] is False


def test_position_sizing_and_blockers_are_preserved() -> None:
    d = _load()
    assert d["position_sizing_magnitude"] == "0.001"
    assert d["position_sizing_authority"] == "GENERATION3_EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY_V1"
    assert d["position_sizing_immutable"] is True
    assert d["remaining_unresolved_execution_fields"] == [
        "timeout_maximum_holding_horizon",
        "cost_accounting_transaction_cost_authority",
    ]
    assert d["remaining_unresolved_execution_field_count"] == 2


def test_authorization_remains_fail_closed() -> None:
    d = _load()
    assert d["generation3_historical_evaluation"] == "NOT_AUTHORIZED"
    assert d["generation3_execution_authorized"] is False
    assert d["terminal_readiness_authority_created"] is False
    assert d["validation_mode"] == "FAIL_CLOSED"
