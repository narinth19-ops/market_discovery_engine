from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "119-generation-3-direction-qualified-execution-semantics-authority-closure.json"
)

HISTORICAL_RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M118_IDENTITY = (
    "sha256:"
    "323aac72cacab9c6545b93701faafcc8dabd180fc343df6bd37c43a620516dfb"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(document: dict[str, object]) -> str:
    material = dict(document)
    material.pop(
        "direction_qualified_execution_semantics_authority_closure_identity"
    )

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
        d[
            "direction_qualified_execution_semantics_authority_closure_identity"
        ]
        == _identity(d)
    )

    assert (
        d["source_m118_identity"]
        == M118_IDENTITY
    )


def test_direction_qualified_family_is_preserved_exactly() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5
    assert d["direction_mutation_authorized"] is False
    assert d["unresolved_hypothesis_rescue_authorized"] is False


def test_resolved_execution_semantics_are_preserved() -> None:
    d = _load()

    assert (
        d["same_bar_collision_semantics"]
        == "AMBIGUOUS_SAME_BAR_BARRIER_TOUCH_FAIL_CLOSED"
    )
    assert (
        d["ambiguous_same_bar_event_treatment"]
        == "EXCLUDE_EXPLICITLY"
    )

    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"
    assert d["timeout_mutation_authorized"] is False

    assert d["position_sizing_magnitude"] == 0.001
    assert d["position_sizing_mutation_authorized"] is False

    assert d["broker_agnostic_cost_scenario_count"] == 6
    assert d["cost_scenario_removal_authorized"] is False


def test_entry_timestamp_authority_remains_unresolved() -> None:
    d = _load()

    assert d["entry_timestamp_value"] is None
    assert d["entry_timestamp_authority_status"] == "UNRESOLVED"

    assert (
        d["entry_timestamp_missing_authority"]
        == "GENERATION3_SCIENTIFIC_ENTRY_TIMESTAMP_VALUE_AUTHORITY"
    )


def test_entry_price_cannot_resolve_before_entry_timestamp() -> None:
    d = _load()

    assert d["entry_price_value"] is None
    assert d["entry_price_authority_status"] == "UNRESOLVED"

    assert (
        d["entry_price_feasibility_constraint"]
        == "EXACT_CANONICAL_BAR_AT_FROZEN_ENTRY_TIMESTAMP"
    )

    assert (
        d["missing_entry_price_behavior"]
        == "EXCLUDE_EVENT_WITH_EXPLICIT_REASON"
    )


def test_tp_sl_numerical_authorities_remain_unresolved() -> None:
    d = _load()

    assert d["take_profit_numerical_value"] is None
    assert d["stop_loss_numerical_value"] is None

    assert (
        d["take_profit_authority_status"]
        == "UNRESOLVED"
    )
    assert (
        d["stop_loss_authority_status"]
        == "UNRESOLVED"
    )

    assert d["generation1_one_atr_tp_inherited"] is False
    assert d["generation1_one_atr_sl_inherited"] is False


def test_old_historical_runtime_authorization_is_not_reusable() -> None:
    d = _load()

    assert d["m78_reusable"] is False
    assert d["historical_evaluation_authorized"] is False
    assert d["runtime_invocation_authorized"] is False

    assert not HISTORICAL_RESULT.exists()


def test_no_post_direction_parameter_selection_is_authorized() -> None:
    d = _load()

    assert d["profitability_conditioned_value_selection_authorized"] is False
    assert d["historical_outcome_conditioned_value_selection_authorized"] is False
    assert d["parameter_optimization_authorized"] is False

    assert not HISTORICAL_RESULT.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert (
        d["terminal_disposition"]
        ==
        "GENERATION3_5_SHORT_EXECUTION_SEMANTICS_AUTHORITY_INCOMPLETE_"
        "ENTRY_TIMESTAMP_ENTRY_PRICE_TP_SL_AUTHORITIES_REQUIRED_"
        "HISTORICAL_EVALUATION_FAIL_CLOSED"
    )
