from __future__ import annotations

import hashlib
import json
from pathlib import Path


PATH = Path(
    "docs/strategy-research/generation-3/"
    "132-generation-3-corrected-historical-runtime-adapter-contract.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M131 = (
    "sha256:"
    "93c026fb10f754b75563834a1ea6dc054d6dceba285bf3cbe4c141c2db996b41"
)

M129 = (
    "sha256:"
    "3aae3e5680d2beac2f378188cb49fa8bdd667cc570cdfb52e23db3c9a0bcc011"
)

M127 = (
    "sha256:"
    "89f843247c2599021c0a992ed7976f6bda634c6a965055d934950278457d5193"
)

EXECUTION_CONTRACT_SHA = (
    "sha256:"
    "c96c67a47cc81037c3602c8b68083c346a6bc4aa1bfec226b20dc35b29a8815c"
)

BACKTEST_SHA = (
    "sha256:"
    "46ac413e8e5b85e5b44dea2b94bdfc7b6b36fff09cbe2f952fa7f30c594846a4"
)


def _load() -> dict:
    return json.loads(PATH.read_text())


def _identity(document: dict) -> str:
    material = dict(document)
    material.pop(
        "corrected_historical_runtime_adapter_contract_identity"
    )
    raw = json.dumps(
        material,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def test_identity() -> None:
    d = _load()

    assert (
        d["corrected_historical_runtime_adapter_contract_identity"]
        == _identity(d)
    )


def test_contract_binds_current_authority_lineage() -> None:
    d = _load()

    assert d["source_m131_identity"] == M131
    assert d["source_m129_identity"] == M129
    assert d["source_m127_identity"] == M127


def test_contract_binds_corrected_execution_implementations() -> None:
    d = _load()

    assert (
        d["required_execution_contract_implementation_identity"]
        == EXECUTION_CONTRACT_SHA
    )
    assert (
        d["required_fixed_hypothesis_backtest_implementation_identity"]
        == BACKTEST_SHA
    )


def test_strategy_scope_is_exact() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5
    assert d["strategy_scope"] == "DIRECTION_QUALIFIED_GENERATION3_FAMILY"


def test_execution_semantics_are_exact() -> None:
    d = _load()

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

    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"


def test_runner_must_use_generation3_contract_explicitly() -> None:
    d = _load()

    assert d["runner_must_construct_generation3_contract"] is True
    assert d["implicit_generation1_contract_fallback_allowed"] is False
    assert d["generation1_execution_contract_reuse_allowed"] is False


def test_runner_must_preserve_scientific_input_binding() -> None:
    d = _load()

    assert d["runtime_input_identity_binding_required"] is True
    assert d["runtime_input_mutation_allowed"] is False
    assert d["hypothesis_family_mutation_allowed"] is False
    assert d["direction_mutation_allowed"] is False
    assert d["barrier_mutation_allowed"] is False
    assert d["timeout_mutation_allowed"] is False
    assert d["position_sizing_mutation_allowed"] is False


def test_cost_family_is_preserved() -> None:
    d = _load()

    assert d["broker_agnostic_cost_scenario_count"] == 6
    assert d["cost_scenario_selection_allowed"] is False
    assert d["cost_scenario_removal_allowed"] is False
    assert d["broker_selection_allowed"] is False


def test_result_materialization_is_separate() -> None:
    d = _load()

    assert d["runner_result_write_allowed"] is False
    assert d["separate_result_materializer_required"] is True
    assert d["result_overwrite_allowed"] is False


def test_runtime_remains_fail_closed() -> None:
    d = _load()

    assert d["runtime_invocation_authorized"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["historical_result_materialization_authorized"] is False
    assert d["live_execution_authorized"] is False

    assert not RESULT.exists()


def test_next_required_milestone() -> None:
    d = _load()

    assert (
        d["next_required_milestone"]
        == "CORRECTED_GENERATION3_HISTORICAL_RUNTIME_ADAPTER_IMPLEMENTATION"
    )


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_CORRECTED_HISTORICAL_RUNTIME_ADAPTER_CONTRACT_FROZEN_"
        "IMPLEMENTATION_REQUIRED_RUNTIME_INVOCATION_NOT_AUTHORIZED"
    )
