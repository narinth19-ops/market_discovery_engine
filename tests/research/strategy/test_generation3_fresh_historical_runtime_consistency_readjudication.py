from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "128-generation-3-fresh-historical-runtime-consistency-readjudication.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M117 = (
    "sha256:"
    "484496142ac0f93ef4e04956d0a814a82bc1a1b182667040d69939d24b6a4baa"
)

M118 = (
    "sha256:"
    "323aac72cacab9c6545b93701faafcc8dabd180fc343df6bd37c43a620516dfb"
)

M121 = (
    "sha256:"
    "d79af069c2202e7e902d6716151ad44f798628b654e9268608015ee395370348"
)

M127 = (
    "sha256:"
    "89f843247c2599021c0a992ed7976f6bda634c6a965055d934950278457d5193"
)

M78 = (
    "sha256:"
    "71f86f0e6fbb585dfaaeb24a338bfa6e432f9b669978c694c87941580cb7bf52"
)


def _load() -> dict:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict) -> str:
    material = dict(d)
    material.pop(
        "fresh_historical_runtime_consistency_readjudication_identity"
    )

    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_current_scientific_lineage() -> None:
    d = _load()

    assert (
        d["fresh_historical_runtime_consistency_readjudication_identity"]
        == _identity(d)
    )

    assert d["source_m117_identity"] == M117
    assert d["source_m118_identity"] == M118
    assert d["source_m121_identity"] == M121
    assert d["source_m127_identity"] == M127


def test_current_direction_qualified_family_is_exact() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5

    assert (
        d["historical_runtime_required_strategy_scope"]
        == "GENERATION3_DIRECTION_QUALIFIED_5_SHORT_HYPOTHESES"
    )


def test_current_execution_semantics_are_exact() -> None:
    d = _load()

    assert (
        d["entry_timestamp_semantics"]
        == "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL"
    )
    assert (
        d["entry_price_semantics"]
        == "OPEN_OF_EXACT_FROZEN_ENTRY_INTERVAL"
    )

    assert d["take_profit_atr_multiple"] == 1.25
    assert d["stop_loss_atr_multiple"] == 0.90

    assert d["barrier_scale_unit"] == "CONDITION_BAR_ATR14_MULTIPLE"

    assert (
        d["same_bar_ambiguity_semantics"]
        == "EXCLUDE_EXPLICITLY"
    )

    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"

    assert d["position_sizing_magnitude"] == 0.001
    assert d["broker_agnostic_cost_scenario_count"] == 6


def test_generation1_default_contract_is_incompatible() -> None:
    d = _load()

    incompatibility = d["existing_runtime_incompatibilities"]

    assert (
        incompatibility["generation1_default_contract_fallback_present"]
        is True
    )

    assert (
        incompatibility["generation1_default_take_profit_atr_multiple"]
        == 1.0
    )
    assert (
        incompatibility["generation1_default_stop_loss_atr_multiple"]
        == 1.0
    )

    assert (
        incompatibility["generation1_default_barriers_match_m127"]
        is False
    )

    assert (
        incompatibility["generation1_default_contract_reusable_for_g3"]
        is False
    )


def test_same_bar_runtime_semantics_are_incompatible() -> None:
    d = _load()

    incompatibility = d["existing_runtime_incompatibilities"]

    assert (
        incompatibility["current_same_bar_runtime_behavior"]
        == "SAME_BAR_BOTH_HIT_STOP_FIRST"
    )

    assert (
        incompatibility["required_same_bar_runtime_behavior"]
        == "EXCLUDE_EXPLICITLY"
    )

    assert (
        incompatibility["same_bar_runtime_semantics_compatible"]
        is False
    )


def test_existing_launcher_and_m78_are_non_reusable() -> None:
    d = _load()

    incompatibility = d["existing_runtime_incompatibilities"]

    assert incompatibility["existing_launcher_binds_m78"] is True
    assert incompatibility["bound_m78_identity"] == M78

    assert d["prior_m78_authorization_reusable"] is False
    assert d["existing_authorized_launcher_reusable"] is False


def test_identity_refreeze_alone_is_insufficient() -> None:
    d = _load()

    assert d["identity_only_refreeze_sufficient"] is False

    assert (
        d["runtime_semantic_correction_required"]
        is True
    )

    assert (
        d["fresh_generation3_execution_contract_required"]
        is True
    )

    assert (
        d["fresh_runtime_implementation_identity_freeze_required"]
        is True
    )

    assert (
        d["fresh_runtime_execution_authorization_required"]
        is True
    )


def test_no_historical_runtime_execution_is_authorized() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["historical_strategy_pnl_computed"] is False

    assert not HISTORICAL.exists()


def test_no_scientific_parameter_mutation_is_authorized() -> None:
    d = _load()

    assert d["direction_mutation_allowed"] is False
    assert d["tp_sl_mutation_allowed"] is False
    assert d["timeout_mutation_allowed"] is False
    assert d["position_sizing_mutation_allowed"] is False
    assert d["cost_scenario_mutation_allowed"] is False

    assert d["profitability_parameter_search_allowed"] is False


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_FRESH_HISTORICAL_RUNTIME_READJUDICATED_"
        "EXISTING_RUNTIME_SEMANTICALLY_INCOMPATIBLE_"
        "GENERATION1_DEFAULT_BARRIER_AND_SAME_BAR_LEAKAGE_"
        "M78_NON_REUSABLE_"
        "CORRECTED_GENERATION3_RUNTIME_IMPLEMENTATION_REQUIRED_"
        "HISTORICAL_EVALUATION_FAIL_CLOSED"
    )
