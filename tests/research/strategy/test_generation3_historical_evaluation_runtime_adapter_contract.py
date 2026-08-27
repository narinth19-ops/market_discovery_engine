import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "73-generation-3-historical-evaluation-runtime-adapter-contract.json"
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def _identity(d: dict) -> str:
    x = dict(d)
    x.pop("historical_evaluation_runtime_adapter_contract_identity")
    payload = json.dumps(
        x,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def test_m73_exists() -> None:
    assert PATH.exists()


def test_identity_recomputes_exactly() -> None:
    d = _load()
    assert (
        d["historical_evaluation_runtime_adapter_contract_identity"]
        == _identity(d)
    )


def test_contract_binds_exact_m72() -> None:
    d = _load()

    assert (
        d[
            "source_historical_evaluation_runtime_implementation_"
            "authority_preflight_identity"
        ]
        == "sha256:49bf39460f2116d99cbbdda6b40984e07e63e16028928aba301800b6f2de53d7"
    )


def test_scientific_primitive_is_exactly_bound() -> None:
    d = _load()

    assert (
        d["scientific_evaluator_primitive_path"]
        == "src/research/strategy/fixed_hypothesis_backtest.py"
    )
    assert (
        d["scientific_evaluator_primitive_sha256"]
        == "sha256:690b34cfb25850dd12493d2bf997165dde95fb2ed66a3f1f894dd94cbd9b2732"
    )
    assert d["scientific_evaluator_primitive_reuse_authorized"] is True


def test_adapter_scope_is_generation3_only() -> None:
    d = _load()

    assert d["adapter_scope"] == "GENERATION3_HISTORICAL_EVALUATION_ONLY"
    assert d["generation2_runtime_promotion_allowed"] is False
    assert d["generation2c_runtime_promotion_allowed"] is False


def test_runner_boundary_is_defined() -> None:
    d = _load()

    assert (
        d["required_runner_path"]
        == "src/research/strategy/generation3_historical_evaluation_runner.py"
    )
    assert d["runner_must_be_generation3_specific"] is True


def test_materializer_boundary_is_defined() -> None:
    d = _load()

    assert (
        d["required_materializer_path"]
        == "src/research/strategy/"
        "generation3_historical_evaluation_materializer.py"
    )
    assert d["materializer_must_be_generation3_specific"] is True


def test_adapter_must_bind_complete_frozen_family() -> None:
    d = _load()

    assert (
        d["authorized_strategy_scope"]
        == "COMPLETE_FROZEN_GENERATION3_FAMILY"
    )
    assert d["strategy_subset_selection_allowed"] is False


def test_position_sizing_remains_exact() -> None:
    d = _load()

    assert d["position_sizing_magnitude"] == "0.001"
    assert d["position_sizing_mutation_allowed"] is False


def test_timeout_remains_exact() -> None:
    d = _load()

    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"
    assert d["timeout_mutation_allowed"] is False


def test_exact_six_cost_scenarios_remain_bound() -> None:
    d = _load()

    assert d["authorized_cost_scenarios"] == [
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    ]
    assert d["cost_scenario_removal_allowed"] is False


def test_runtime_input_identity_binding_is_required() -> None:
    d = _load()

    assert d["runtime_input_identity_binding_required"] is True
    assert d["runtime_input_mutation_allowed"] is False


def test_result_contract_must_be_deterministic() -> None:
    d = _load()

    assert d["canonical_result_schema_required"] is True
    assert d["deterministic_materialization_required"] is True
    assert d["canonical_result_destination_freeze_required"] is True


def test_runtime_is_one_shot_and_no_overwrite() -> None:
    d = _load()

    assert d["one_shot_execution_required"] is True
    assert d["result_overwrite_allowed"] is False


def test_adapter_cannot_optimize() -> None:
    d = _load()

    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["parameter_search_allowed"] is False
    assert d["result_dependent_parameter_mutation_allowed"] is False


def test_broker_specific_execution_remains_outside_scope() -> None:
    d = _load()

    assert d["broker_selected"] is False
    assert d["broker_specific_cost_authority_required"] is False
    assert d["broker_specific_execution_claim_authorized"] is False


def test_m73_does_not_authorize_runtime_execution() -> None:
    d = _load()

    assert d["runtime_invocation_authorized"] is False
    assert d["historical_evaluation_invoked_by_this_artifact"] is False
    assert d["generation3_historical_outcomes_evaluated"] is False
    assert d["generation3_historical_result_count"] == 0


def test_live_execution_remains_unauthorized() -> None:
    d = _load()

    assert d["generation3_execution_authorized"] is False
    assert d["live_execution_authorized"] is False


def test_validation_remains_fail_closed() -> None:
    d = _load()

    assert (
        d["validation_mode"]
        == "FAIL_CLOSED_TO_EXACT_GENERATION3_RUNTIME_ADAPTER_CONTRACT"
    )


def test_terminal_state_requires_adapter_implementation() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "GENERATION3_RUNTIME_ADAPTER_CONTRACT_FROZEN_IMPLEMENTATION_REQUIRED"
    )
