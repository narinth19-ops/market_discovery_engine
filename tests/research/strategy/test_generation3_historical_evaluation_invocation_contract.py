from __future__ import annotations

import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "70-generation-3-historical-evaluation-invocation-contract.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_historical_evaluation_invocation_contract_exists() -> None:
    assert PATH.exists()


def test_contract_binds_exact_m69_authorization_boundary() -> None:
    d = _load()

    assert (
        d["source_historical_evaluation_authorization_boundary_identity"]
        == "sha256:1b1ce0a0edb62055ea4481588a6f707a733d9e49f5aa7f838cf7235ce8426d5f"
    )


def test_contract_binds_frozen_scientific_authorities() -> None:
    d = _load()

    assert (
        d["source_position_sizing_resolution_identity"]
        == "sha256:bb4f5cc7735e78e93d99481e74a07135712c0decb52bbd123d4f979ffd91c271"
    )
    assert (
        d["source_timeout_resolution_identity"]
        == "sha256:8937b61813a2d0812725064bdf7936722ad7b54ab1c669dffbe22d09ed3f04d7"
    )
    assert (
        d["source_cost_robustness_authority_identity"]
        == "sha256:98cf957a207b9a86218f743c1f69eb8a42b72da038a416ea0567703c97422e9a"
    )


def test_invocation_scope_is_exactly_frozen_primary_experiment() -> None:
    d = _load()

    assert (
        d["authorized_strategy_scope"]
        == "COMPLETE_FROZEN_GENERATION3_FAMILY"
    )
    assert (
        d["historical_evaluation_scope"]
        == "FROZEN_PRIMARY_SCIENTIFIC_ROBUSTNESS_EXPERIMENT_ONLY"
    )


def test_exact_six_cost_scenarios_are_bound() -> None:
    d = _load()

    assert d["authorized_cost_scenarios"] == [
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    ]


def test_position_sizing_is_bound_exactly() -> None:
    d = _load()

    assert d["position_sizing_magnitude"] == "0.001"
    assert (
        d["position_sizing_authority"]
        == "GENERATION3_EXPLICIT_EX_ANTE_OWNER_CAPITAL_POLICY_V1"
    )


def test_timeout_is_bound_exactly() -> None:
    d = _load()

    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"
    assert (
        d["timeout_authority"]
        == "GENERATION3_EXPLICIT_EX_ANTE_OWNER_TEMPORAL_POLICY_V1"
    )


def test_invocation_contract_does_not_optimize() -> None:
    d = _load()

    assert d["optimization_authorized"] is False
    assert d["parameter_search_authorized"] is False
    assert d["scenario_selection_or_removal_authorized"] is False
    assert d["timeout_sensitivity_analysis_authorized"] is False
    assert d["position_sizing_sensitivity_analysis_authorized"] is False


def test_broker_specific_authority_is_not_required_for_scientific_scope() -> None:
    d = _load()

    assert (
        d["broker_specific_cost_authority_required_for_authorized_scope"]
        is False
    )
    assert d["broker_selected"] is False
    assert d["broker_specific_execution_claim_authorized"] is False


def test_invocation_contract_is_not_itself_execution() -> None:
    d = _load()

    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_outcomes_evaluated"] is False
    assert d["generation3_historical_result_count"] == 0


def test_separate_runtime_invocation_is_required() -> None:
    d = _load()

    assert d["separate_runtime_invocation_required"] is True
    assert d["runtime_invocation_authorized"] is False


def test_live_generation3_execution_remains_unauthorized() -> None:
    d = _load()

    assert d["generation3_execution_authorized"] is False
    assert d["live_execution_authorized"] is False


def test_validation_remains_fail_closed_to_exact_scope() -> None:
    d = _load()

    assert d["validation_mode"] == "FAIL_CLOSED_TO_EXACT_AUTHORIZED_SCOPE"


def test_contract_requires_pre_result_immutability() -> None:
    d = _load()

    assert d["invocation_contract_must_predate_first_result"] is True
    assert d["authority_mutation_after_first_result_allowed"] is False


def test_terminal_state_is_invocation_ready_but_not_invoked() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "HISTORICAL_EVALUATION_INVOCATION_CONTRACT_FROZEN"
    )
    assert (
        d["generation3_historical_evaluation"]
        == "AUTHORIZED_NOT_YET_INVOKED"
    )
