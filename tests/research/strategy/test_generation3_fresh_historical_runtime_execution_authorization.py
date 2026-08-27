import hashlib
import json
from pathlib import Path


AUTH = Path(
    "docs/strategy-research/generation-3/"
    "139-generation-3-fresh-historical-runtime-execution-authorization.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M134 = (
    "sha256:27ac249804b461707bef5040896a0d34"
    "e4aa81d2a978bfea98a2ba42d65fc007"
)

M135 = (
    "sha256:0747efac0715b30f4d05c8e2d63ccd"
    "ba837c2689ae66ba0c18192bf18fe57ee1"
)

M136 = (
    "sha256:81f2e2831f41482acd750e15717e5c8c"
    "44bebc37a9551667fea1479ca3e4a6f8"
)

M138 = (
    "sha256:b9319cb9787416ef6d588ce37a1282d9"
    "bbfbc1d04cc8e14b98004c8045f2d078"
)

OLD_M78 = (
    "sha256:71f86f0e6fbb585dfaaeb24a338bfa6"
    "e432f9b669978c694c87941580cb7bf52"
)

EXECUTION_CONTRACT_IMPLEMENTATION = (
    "sha256:c96c67a47cc81037c3602c8b68083c3"
    "46a6bc4aa1bfec226b20dc35b29a8815c"
)

BACKTEST_IMPLEMENTATION = (
    "sha256:46ac413e8e5b85e5b44dea2b94bdfc7"
    "b6b36fff09cbe2f952fa7f30c594846a4"
)

RUNNER_IMPLEMENTATION = (
    "sha256:6f67190b325c8b0f6a84d1b84cfa376"
    "e3667b14968ea620544fe4d83566b9744"
)

MATERIALIZER_IMPLEMENTATION = (
    "sha256:cf60b42ecce767bf3c5e418d4c907cdc"
    "d7075cdc8831965e138fd5523824df01"
)


def load() -> dict:
    return json.loads(AUTH.read_text())


def identity(document: dict) -> str:
    payload = dict(document)
    payload.pop(
        "fresh_historical_runtime_execution_authorization_identity",
        None,
    )
    raw = json.dumps(
        payload,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def test_authorization_artifact_exists() -> None:
    assert AUTH.exists()


def test_authorization_identity_is_exact() -> None:
    d = load()

    assert (
        d["fresh_historical_runtime_execution_authorization_identity"]
        == identity(d)
    )


def test_current_fresh_authority_lineage_is_exact() -> None:
    d = load()

    assert d["source_m134_identity"] == M134
    assert d["source_m135_identity"] == M135
    assert d["source_m136_identity"] == M136
    assert d["source_m138_identity"] == M138


def test_exact_runtime_implementations_are_bound() -> None:
    d = load()

    assert (
        d["execution_contract_implementation_identity"]
        == EXECUTION_CONTRACT_IMPLEMENTATION
    )
    assert (
        d["fixed_hypothesis_backtest_implementation_identity"]
        == BACKTEST_IMPLEMENTATION
    )
    assert (
        d["historical_evaluation_runner_implementation_identity"]
        == RUNNER_IMPLEMENTATION
    )
    assert (
        d["historical_result_materializer_implementation_identity"]
        == MATERIALIZER_IMPLEMENTATION
    )


def test_exact_direction_qualified_family_is_authorized() -> None:
    d = load()

    assert (
        d["strategy_scope"]
        == "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    )
    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5

    assert d["direction_mutation_allowed"] is False
    assert d["hypothesis_family_mutation_allowed"] is False


def test_entry_and_barrier_semantics_are_exact() -> None:
    d = load()

    assert (
        d["entry_timestamp_semantics"]
        == "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL"
    )
    assert (
        d["entry_price_semantics"]
        == "OPEN_OF_EXACT_FROZEN_ENTRY_INTERVAL"
    )

    assert d["take_profit_atr14_multiple"] == 1.25
    assert d["stop_loss_atr14_multiple"] == 0.90

    assert (
        d["ambiguous_same_bar_barrier_treatment"]
        == "EXCLUDE_EXPLICITLY"
    )
    assert d["same_bar_ambiguous_events_are_exclusions"] is True
    assert (
        d["same_bar_synthetic_trade_materialization_allowed"]
        is False
    )


def test_timeout_sizing_and_cost_family_are_exact() -> None:
    d = load()

    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"
    assert d["position_sizing_magnitude"] == "0.001"

    assert d["broker_agnostic_cost_scenario_count"] == 6
    assert d["authorized_cost_scenarios"] == [
        "S00_EXPLICIT_ZERO",
        "S01_SPREAD",
        "S02_COMMISSION",
        "S03_SLIPPAGE",
        "S04_FINANCING",
        "S05_JOINT",
    ]

    assert d["cost_scenario_selection_or_removal_authorized"] is False


def test_result_destination_and_identity_contract_are_exact() -> None:
    d = load()

    assert (
        d["historical_result_destination"]
        == (
            "results/strategy_research/generation_3/"
            "historical_evaluation_result.json"
        )
    )

    assert (
        d["result_identity_algorithm"]
        == "SHA256_CANONICAL_JSON_SORT_KEYS_COMPACT_SEPARATORS"
    )
    assert (
        d["result_identity_field"]
        == "historical_evaluation_result_identity"
    )

    assert d["result_identity_required"] is True
    assert d["result_overwrite_allowed"] is False
    assert d["result_exclusive_create_required"] is True


def test_fresh_authorization_is_one_shot() -> None:
    d = load()

    assert d["runtime_invocation_authorized"] is True
    assert d["historical_result_materialization_authorized"] is True
    assert d["one_shot_execution_authorized"] is True

    assert d["authorization_must_predate_first_result"] is True
    assert d["authorization_reusable_after_invocation"] is False
    assert d["result_overwrite_allowed"] is False


def test_old_m78_authorization_is_non_reusable() -> None:
    d = load()

    assert d["stale_m78_execution_authorization_identity"] == OLD_M78
    assert d["old_m78_execution_authorization_reusable"] is False
    assert d["old_runtime_lineage_reusable"] is False


def test_authorization_cannot_mutate_scientific_contract() -> None:
    d = load()

    assert d["runtime_input_identity_binding_required"] is True
    assert d["runtime_input_mutation_allowed"] is False
    assert d["scientific_parameter_mutation_allowed"] is False

    assert d["optimization_authorized"] is False
    assert d["parameter_search_authorized"] is False

    assert d["direction_mutation_allowed"] is False
    assert d["hypothesis_family_mutation_allowed"] is False
    assert d["barrier_value_mutation_allowed"] is False
    assert d["timeout_mutation_allowed"] is False
    assert d["position_sizing_mutation_allowed"] is False


def test_authorization_does_not_claim_execution_has_occurred() -> None:
    d = load()

    assert d["actual_runtime_invocation_performed"] is False
    assert d["historical_result_created_by_this_artifact"] is False
    assert d["historical_pnl_inspected_by_this_artifact"] is False

    assert not RESULT.exists()


def test_live_or_broker_specific_execution_is_not_authorized() -> None:
    d = load()

    assert d["broker_selection_authorized"] is False
    assert d["broker_specific_execution_authorized"] is False
    assert d["live_execution_authorized"] is False


def test_next_step_is_separate_actual_one_shot_invocation() -> None:
    d = load()

    assert (
        d["next_required_milestone"]
        == (
            "SEPARATE_ACTUAL_ONE_SHOT_GENERATION3_HISTORICAL_"
            "RUNTIME_INVOCATION"
        )
    )


def test_terminal_disposition() -> None:
    d = load()

    assert (
        d["terminal_disposition"]
        == (
            "FRESH_GENERATION3_HISTORICAL_RUNTIME_EXECUTION_"
            "AUTHORIZED_NOT_INVOKED"
        )
    )
