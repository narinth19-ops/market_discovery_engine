from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "122-generation-3-tp-sl-barrier-scale-authority-closure.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M121 = (
    "sha256:"
    "d79af069c2202e7e902d6716151ad44f798628b654e9268608015ee395370348"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("tp_sl_barrier_scale_authority_closure_identity")
    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_lineage() -> None:
    d = _load()

    assert (
        d["tp_sl_barrier_scale_authority_closure_identity"]
        == _identity(d)
    )
    assert d["source_m121_identity"] == M121


def test_current_execution_semantics_remain_frozen() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5

    assert d["entry_timestamp_status"] == "RESOLVED"
    assert d["entry_price_status"] == "RESOLVED"

    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"

    assert d["same_bar_ambiguity_treatment"] == "EXCLUDE_EXPLICITLY"


def test_tp_sl_are_still_unresolved() -> None:
    d = _load()

    assert d["take_profit_atr_multiple_selected"] is False
    assert d["stop_loss_atr_multiple_selected"] is False

    assert d["take_profit_atr_multiple"] is None
    assert d["stop_loss_atr_multiple"] is None

    assert d["take_profit_status"] == "UNRESOLVED"
    assert d["stop_loss_status"] == "UNRESOLVED"


def test_existing_direction_authority_track_did_not_resolve_barriers() -> None:
    d = _load()

    assert d["m81_take_profit_resolution_by_artifact"] is False
    assert d["m81_stop_loss_resolution_by_artifact"] is False

    assert d["m82_take_profit_selected"] is False
    assert d["m82_stop_loss_selected"] is False

    assert d["m83_take_profit_selected"] is False
    assert d["m83_stop_loss_selected"] is False


def test_native_scale_authority_does_not_exist_for_barriers() -> None:
    d = _load()

    assert d["generation3_native_barrier_scale_authority_available"] is False
    assert d["unique_mechanistic_tp_multiple_available"] is False
    assert d["unique_mechanistic_sl_multiple_available"] is False


def test_generation1_and_implementation_defaults_are_not_authority() -> None:
    d = _load()

    assert d["generation1_one_atr_take_profit_authoritative"] is False
    assert d["generation1_one_atr_stop_loss_authoritative"] is False

    assert d["implementation_one_atr_take_profit_authoritative"] is False
    assert d["implementation_one_atr_stop_loss_authoritative"] is False


def test_barrier_values_cannot_be_selected_from_historical_performance() -> None:
    d = _load()

    assert d["historical_profitability_conditioned_selection_allowed"] is False
    assert d["tp_sl_parameter_search_allowed"] is False
    assert d["reward_risk_optimization_allowed"] is False
    assert d["post_outcome_barrier_retuning_allowed"] is False


def test_new_ex_ante_barrier_authority_is_required() -> None:
    d = _load()

    assert d["barrier_scale_authority_required"] == (
        "GENERATION3_EXPLICIT_EX_ANTE_TP_SL_BARRIER_SCALE_POLICY"
    )

    assert d["barrier_scale_owner_or_external_authority_required"] is True


def test_historical_evaluation_remains_fail_closed() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["runtime_invocation_authorized"] is False
    assert not HISTORICAL.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_TP_SL_BARRIER_SCALE_AUTHORITY_UNAVAILABLE_"
        "EXPLICIT_EX_ANTE_BARRIER_POLICY_REQUIRED_"
        "HISTORICAL_EVALUATION_FAIL_CLOSED"
    )
