import hashlib
import json
from pathlib import Path

PATH = Path(
    "docs/strategy-research/generation-3/"
    "72-generation-3-historical-evaluation-runtime-implementation-authority-preflight.json"
)

M71 = (
    "sha256:"
    "14f53be5daff8951160447e13852eed58341fff43517e5e5e383194d5530ee1d"
)

FIXED_BACKTEST_PATH = "src/research/strategy/fixed_hypothesis_backtest.py"
FIXED_BACKTEST_SHA256 = (
    "690b34cfb25850dd"  # prefix must be replaced by exact full digest in artifact
)


def _load() -> dict:
    assert PATH.exists(), f"missing required artifact: {PATH}"
    return json.loads(PATH.read_text())


def test_m72_exists() -> None:
    assert PATH.exists()


def test_m72_binds_exact_m71_authority() -> None:
    d = _load()

    assert (
        d["source_runtime_historical_evaluation_invocation_authority_identity"]
        == M71
    )


def test_runtime_surface_adjudication_is_explicit() -> None:
    d = _load()

    assert (
        d["runtime_surface_disposition"]
        == "NARROW_GENERATION3_RUNTIME_ADAPTER_REQUIRED"
    )


def test_fixed_hypothesis_backtest_is_identified_as_scientific_primitive() -> None:
    d = _load()

    assert (
        d["scientific_evaluator_primitive_path"]
        == FIXED_BACKTEST_PATH
    )
    assert d["scientific_evaluator_primitive_reuse_authorized"] is True


def test_existing_generation2_runtime_surfaces_are_not_promoted() -> None:
    d = _load()

    assert d["generation2_runtime_promotion_allowed"] is False
    assert d["generation2c_runtime_promotion_allowed"] is False


def test_generation3_specific_runner_is_required() -> None:
    d = _load()

    assert d["generation3_runtime_runner_required"] is True
    assert d["generation3_runtime_runner_path"] is None
    assert d["generation3_runtime_runner_identity"] is None


def test_generation3_specific_materializer_is_required() -> None:
    d = _load()

    assert d["generation3_result_materializer_required"] is True
    assert d["generation3_result_materializer_path"] is None
    assert d["generation3_result_materializer_identity"] is None


def test_exact_frozen_scientific_inputs_remain_bound() -> None:
    d = _load()

    assert d["position_sizing_magnitude"] == "0.001"
    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"

    assert d["authorized_cost_scenarios"] == [
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    ]


def test_complete_frozen_generation3_family_is_required() -> None:
    d = _load()

    assert (
        d["authorized_strategy_scope"]
        == "COMPLETE_FROZEN_GENERATION3_FAMILY"
    )


def test_runtime_inputs_require_exact_immutable_binding() -> None:
    d = _load()

    assert d["runtime_input_identity_binding_required"] is True
    assert d["runtime_input_mutation_allowed"] is False


def test_canonical_result_destination_must_be_frozen_later() -> None:
    d = _load()

    assert d["canonical_result_destination_freeze_required"] is True
    assert d["canonical_result_destination"] is None


def test_runtime_invocation_remains_unauthorized() -> None:
    d = _load()

    assert d["runtime_invocation_authorized"] is False
    assert d["historical_evaluation_invoked_by_this_artifact"] is False


def test_no_historical_result_is_created() -> None:
    d = _load()

    assert d["generation3_historical_outcomes_evaluated"] is False
    assert d["generation3_historical_result_count"] == 0


def test_optimization_and_parameter_mutation_remain_prohibited() -> None:
    d = _load()

    assert d["generation3_optimization"] == "NOT_AUTHORIZED"
    assert d["position_sizing_mutation_allowed"] is False
    assert d["timeout_mutation_allowed"] is False
    assert d["cost_scenario_removal_allowed"] is False


def test_broker_specific_execution_remains_outside_scope() -> None:
    d = _load()

    assert d["broker_selected"] is False
    assert d["broker_specific_execution_claim_authorized"] is False


def test_live_execution_remains_unauthorized() -> None:
    d = _load()

    assert d["generation3_execution_authorized"] is False
    assert d["live_execution_authorized"] is False


def test_validation_remains_fail_closed() -> None:
    d = _load()

    assert (
        d["validation_mode"]
        == "FAIL_CLOSED_TO_EXACT_RUNTIME_IMPLEMENTATION_SCOPE"
    )


def test_terminal_state_requires_runtime_adapter_materialization() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        == "GENERATION3_RUNTIME_ADAPTER_IMPLEMENTATION_REQUIRED"
    )
