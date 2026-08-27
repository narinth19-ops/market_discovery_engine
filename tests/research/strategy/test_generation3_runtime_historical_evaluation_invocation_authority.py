import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "71-generation-3-runtime-historical-evaluation-invocation-authority.json"
)

M70_ID = (
    "sha256:"
    "1bbae882ed1c95e6b76ac223d222aa53a42003bf793af2ee5270466c58a77920"
)

M53_ID = (
    "sha256:"
    "bb4f5cc7735e78e93d99481e74a07135712c0decb52bbd123d4f979ffd91c271"
)

M60_ID = (
    "sha256:"
    "98cf957a207b9a86218f743c1f69eb8a42b72da038a416ea0567703c97422e9a"
)

M67_ID = (
    "sha256:"
    "8937b61813a2d0812725064bdf7936722ad7b54ab1c669dffbe22d09ed3f04d7"
)

SCENARIOS = [
    "S00_EXPLICIT_ZERO",
    "S01_SPREAD",
    "S02_COMMISSION",
    "S03_SLIPPAGE",
    "S04_FINANCING",
    "S05_JOINT",
]


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def _identity(document: dict) -> str:
    d = dict(document)
    d.pop("runtime_historical_evaluation_invocation_authority_identity")
    payload = json.dumps(
        d,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def test_runtime_invocation_authority_exists() -> None:
    assert PATH.exists()


def test_identity_recomputes_exactly() -> None:
    d = _load()

    assert (
        d["runtime_historical_evaluation_invocation_authority_identity"]
        == _identity(d)
    )


def test_authority_binds_exact_m70_invocation_contract() -> None:
    d = _load()

    assert (
        d["source_historical_evaluation_invocation_contract_identity"]
        == M70_ID
    )


def test_authority_binds_exact_frozen_scientific_authorities() -> None:
    d = _load()

    assert d["source_position_sizing_resolution_identity"] == M53_ID
    assert d["source_cost_robustness_authority_identity"] == M60_ID
    assert d["source_timeout_resolution_identity"] == M67_ID


def test_complete_frozen_generation3_family_is_required() -> None:
    d = _load()

    assert (
        d["authorized_strategy_scope"]
        == "COMPLETE_FROZEN_GENERATION3_FAMILY"
    )
    assert d["strategy_family_mutation_allowed"] is False
    assert d["strategy_selection_after_results_allowed"] is False


def test_position_sizing_is_exactly_bound() -> None:
    d = _load()

    assert d["position_sizing_magnitude"] == "0.001"
    assert d["position_sizing_mutation_allowed"] is False


def test_timeout_is_exactly_bound() -> None:
    d = _load()

    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"
    assert d["timeout_mutation_allowed"] is False
    assert d["timeout_sensitivity_analysis_authorized"] is False


def test_exact_six_cost_scenarios_are_bound() -> None:
    d = _load()

    assert d["authorized_cost_scenarios"] == SCENARIOS
    assert d["cost_scenario_selection_or_removal_authorized"] is False


def test_runtime_implementation_identity_is_required_but_not_invented() -> None:
    d = _load()

    assert d["runtime_evaluator_identity_required"] is True
    assert d["runtime_runner_identity_required"] is True
    assert d["runtime_materializer_identity_required"] is True
    assert d["runtime_result_schema_identity_required"] is True

    assert d["selected_runtime_evaluator_identity"] is None
    assert d["selected_runtime_runner_identity"] is None
    assert d["selected_runtime_materializer_identity"] is None
    assert d["selected_runtime_result_schema_identity"] is None


def test_runtime_inputs_require_immutable_identity_binding() -> None:
    d = _load()

    assert d["historical_input_artifact_identities_required"] is True
    assert d["historical_input_mutation_after_invocation_allowed"] is False
    assert d["input_ordering_must_be_deterministic"] is True


def test_canonical_result_destination_must_be_frozen_before_execution() -> None:
    d = _load()

    assert d["canonical_result_destination_required"] is True
    assert d["selected_canonical_result_destination"] is None
    assert d["result_destination_must_be_absent_before_invocation"] is True
    assert d["result_overwrite_allowed"] is False


def test_execution_is_one_shot_and_no_overwrite() -> None:
    d = _load()

    assert d["one_shot_historical_invocation_required"] is True
    assert d["repeat_invocation_without_new_authority_allowed"] is False
    assert d["result_overwrite_allowed"] is False


def test_no_historical_result_is_created_by_m71() -> None:
    d = _load()

    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_outcomes_evaluated"] is False
    assert d["generation3_historical_result_count"] == 0


def test_optimization_and_post_result_mutation_are_prohibited() -> None:
    d = _load()

    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["parameter_optimization_authorized"] is False
    assert d["authority_mutation_after_first_result_allowed"] is False
    assert d["result_dependent_authority_creation_allowed"] is False


def test_broker_specific_execution_is_outside_scientific_scope() -> None:
    d = _load()

    assert d["broker_selected"] is False
    assert d["broker_specific_execution_claim_authorized"] is False
    assert (
        d["broker_specific_cost_authority_status"]
        == "UNRESOLVED_DEPLOYMENT_ONLY"
    )


def test_live_execution_remains_unauthorized() -> None:
    d = _load()

    assert d["generation3_execution_authorized"] is False
    assert d["live_execution_authorized"] is False


def test_validation_remains_fail_closed() -> None:
    d = _load()

    assert (
        d["validation_mode"]
        == "FAIL_CLOSED_TO_EXACT_AUTHORIZED_RUNTIME_SCOPE"
    )


def test_terminal_state_is_preflight_ready_only() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "RUNTIME_HISTORICAL_EVALUATION_INVOCATION_AUTHORITY_PREFLIGHT_READY"
    )
    assert d["runtime_invocation_authorized"] is False
    assert (
        d["runtime_implementation_authority_freeze_required"]
        is True
    )
