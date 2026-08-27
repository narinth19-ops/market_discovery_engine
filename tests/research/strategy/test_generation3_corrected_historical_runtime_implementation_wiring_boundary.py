from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

PATH = Path(
    "docs/strategy-research/generation-3/"
    "131-generation-3-corrected-historical-runtime-implementation-wiring-boundary.json"
)

RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M128 = (
    "sha256:"
    "95dc0af76a43dbc6ac1a23bde38385d940b055a29c441042feb126baaf858094"
)

M129 = (
    "sha256:"
    "3aae3e5680d2beac2f378188cb49fa8bdd667cc570cdfb52e23db3c9a0bcc011"
)

M130_COMMIT = "3b25e9cf6013e1b92ad89f2784de54fb537f5fc9"

EXECUTION_CONTRACT_SHA = (
    "sha256:"
    "c96c67a47cc81037c3602c8b68083c346a6bc4aa1bfec226b20dc35b29a8815c"
)

BACKTEST_SHA = (
    "sha256:"
    "46ac413e8e5b85e5b44dea2b94bdfc7b6b36fff09cbe2f952fa7f30c594846a4"
)

RUNNER_SHA = (
    "sha256:"
    "a9d5b513f01033a1e195f34b70934810f5e26e1cdbeb06351ebd012b063e78ec"
)

LAUNCHER_SHA = (
    "sha256:"
    "e25af44d182701e23a78b4f45d6b157c4b1d8d83a02fe99b4c9337ca7dff7487"
)

OLD_M76 = (
    "sha256:"
    "f60e1b5f8d236aea424e42fcd5246235f6724d4354f45f23480b58da20eb93b1"
)

OLD_M78 = (
    "sha256:"
    "71f86f0e6fbb585dfaaeb24a338bfa6e432f9b669978c694c87941580cb7bf52"
)


def _load() -> dict:
    return json.loads(PATH.read_text())


def _identity(document: dict) -> str:
    material = dict(document)
    material.pop(
        "corrected_historical_runtime_implementation_wiring_boundary_identity"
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
        d[
            "corrected_historical_runtime_implementation_wiring_boundary_identity"
        ]
        == _identity(d)
    )


def test_current_scientific_lineage_is_bound() -> None:
    d = _load()
    assert d["source_m128_identity"] == M128
    assert d["source_m129_identity"] == M129
    assert d["source_m130_commit"] == M130_COMMIT


def test_corrected_execution_implementation_is_present() -> None:
    d = _load()

    assert (
        d["corrected_execution_contract_implementation_identity"]
        == EXECUTION_CONTRACT_SHA
    )
    assert (
        d["corrected_fixed_hypothesis_backtest_implementation_identity"]
        == BACKTEST_SHA
    )

    assert d["corrected_generation3_execution_contract_implemented"] is True
    assert d["corrected_same_bar_exclusion_implemented"] is True


def test_current_runner_is_not_yet_corrected_runtime_execution_surface() -> None:
    d = _load()

    assert d["current_historical_runner_identity"] == RUNNER_SHA

    assert d["historical_runner_is_fail_closed_stub"] is True
    assert d["historical_runner_executes_corrected_generation3_contract"] is False
    assert d["historical_runner_materializes_historical_result"] is False

    assert d["historical_runner_reimplementation_required"] is True


def test_current_launcher_is_stale() -> None:
    d = _load()

    assert d["current_authorized_launcher_identity"] == LAUNCHER_SHA
    assert d["launcher_binds_old_m76_identity"] == OLD_M76
    assert d["launcher_binds_old_m78_identity"] == OLD_M78

    assert d["old_m76_reusable"] is False
    assert d["old_m77_reusable"] is False
    assert d["old_m78_reusable"] is False
    assert d["old_authorized_launcher_reusable"] is False


def test_identity_only_refreeze_is_prohibited() -> None:
    d = _load()

    assert d["identity_only_refreeze_allowed"] is False
    assert d["fresh_runtime_identity_freeze_authorized"] is False
    assert d["fresh_runtime_input_preflight_authorized"] is False
    assert d["fresh_runtime_execution_authorization_allowed"] is False


def test_corrected_runtime_requirements_are_exact() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5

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
    assert d["position_sizing_magnitude"] == "0.001"
    assert d["broker_agnostic_cost_scenario_count"] == 6


def test_generation1_runtime_defaults_must_not_leak() -> None:
    d = _load()

    assert d["generation1_execution_contract_reusable_for_g3"] is False
    assert d["generation1_one_atr_tp_inheritance_allowed"] is False
    assert d["generation1_one_atr_sl_inheritance_allowed"] is False
    assert d["generation1_same_bar_stop_first_allowed"] is False
    assert d["implicit_generation1_evaluator_fallback_allowed"] is False


def test_historical_evaluation_remains_closed() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["historical_result_materialization_authorized"] is False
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
        "GENERATION3_CORRECTED_HISTORICAL_RUNTIME_IMPLEMENTATION_WIRING_"
        "INCOMPLETE_CORRECTED_RUNTIME_ADAPTER_IMPLEMENTATION_REQUIRED_"
        "IDENTITY_REFREEZE_NOT_YET_AUTHORIZED_HISTORICAL_EVALUATION_FAIL_CLOSED"
    )
