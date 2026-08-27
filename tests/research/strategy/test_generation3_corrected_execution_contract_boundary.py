from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "129-generation-3-corrected-execution-contract-boundary.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M121 = (
    "sha256:"
    "d79af069c2202e7e902d6716151ad44f798628b654e9268608015ee395370348"
)

M127 = (
    "sha256:"
    "89f843247c2599021c0a992ed7976f6bda634c6a965055d934950278457d5193"
)

M128 = (
    "sha256:"
    "95dc0af76a43dbc6ac1a23bde38385d940b055a29c441042feb126baaf858094"
)


def _load() -> dict:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict) -> str:
    material = dict(d)
    material.pop(
        "corrected_generation3_execution_contract_boundary_identity"
    )

    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode()

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_lineage() -> None:
    d = _load()

    assert (
        d[
            "corrected_generation3_execution_contract_boundary_identity"
        ]
        == _identity(d)
    )

    assert d["source_m121_identity"] == M121
    assert d["source_m127_identity"] == M127
    assert d["source_m128_identity"] == M128


def test_contract_is_generation3_specific() -> None:
    d = _load()

    assert (
        d["required_contract_class"]
        == "GENERATION3_DIRECTION_QUALIFIED_EXECUTION_CONTRACT"
    )

    assert d["generation1_contract_reuse_allowed"] is False
    assert d["generation1_contract_mutation_allowed"] is False

    assert d["generation3_contract_must_be_distinct"] is True


def test_direction_and_family_scope_are_frozen() -> None:
    d = _load()

    assert d["direction"] == -1
    assert d["direction_semantics"] == "SHORT"

    assert d["qualified_hypothesis_count"] == 5

    assert (
        d["strategy_scope"]
        == "GENERATION3_DIRECTION_QUALIFIED_5_SHORT_HYPOTHESES"
    )


def test_entry_semantics_are_exact() -> None:
    d = _load()

    assert (
        d["entry_timing"]
        == "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL_OPEN"
    )

    assert d["entry_offset_minutes"] == 1

    assert (
        d["missing_entry_interval_behavior"]
        == "EXCLUDE_EVENT_WITH_EXPLICIT_REASON"
    )

    assert d["skip_forward_to_later_available_bar_allowed"] is False


def test_atr_and_barrier_semantics_are_exact() -> None:
    d = _load()

    assert d["atr_authority"] == "CONDITION_BAR_ATR14"

    assert d["take_profit_atr_multiple"] == 1.25
    assert d["stop_loss_atr_multiple"] == 0.90

    assert (
        d["barrier_scale_unit"]
        == "CONDITION_BAR_ATR14_MULTIPLE"
    )


def test_same_bar_semantics_are_fail_closed() -> None:
    d = _load()

    assert (
        d["collision_policy"]
        == "AMBIGUOUS_SAME_BAR_BOTH_HIT_EXCLUDE_EXPLICITLY"
    )

    assert d["stop_loss_first_assumption_allowed"] is False
    assert d["take_profit_first_assumption_allowed"] is False


def test_timeout_semantics_are_frozen() -> None:
    d = _load()

    assert d["timeout_bars"] == 10
    assert d["timeout_unit"] == "canonical_source_bars"

    assert d["timeout_mutation_allowed"] is False


def test_return_and_cost_semantics_are_fixed() -> None:
    d = _load()

    assert (
        d["return_convention"]
        == "SHORT_ENTRY_MINUS_EXIT_OVER_ENTRY"
    )

    assert (
        d["cost_accounting"]
        == "NET_EQUALS_GROSS_MINUS_ADDITIVE_RETURN_COSTS"
    )

    assert d["broker_agnostic_cost_scenario_count"] == 6
    assert d["position_sizing_magnitude"] == 0.001


def test_no_outcome_dependent_mutation_is_allowed() -> None:
    d = _load()

    assert d["optimization_authorized"] is False
    assert d["parameter_search_authorized"] is False
    assert d["barrier_retuning_allowed"] is False
    assert d["direction_mutation_allowed"] is False
    assert d["timeout_mutation_allowed"] is False


def test_runtime_still_fail_closed() -> None:
    d = _load()

    assert d["execution_contract_implemented"] is False

    assert (
        d["corrected_evaluator_implementation_required"]
        is True
    )

    assert (
        d["fresh_runtime_identity_freeze_required"]
        is True
    )

    assert (
        d["fresh_runtime_execution_authorization_required"]
        is True
    )

    assert d["runtime_invocation_authorized"] is False
    assert d["historical_evaluation_authorized"] is False

    assert not HISTORICAL.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_CORRECTED_EXECUTION_CONTRACT_BOUNDARY_FROZEN_"
        "5_SHORT_T_PLUS_ONE_OPEN_TP_1_25_ATR_SL_0_90_ATR_"
        "SAME_BAR_AMBIGUITY_EXCLUDE_TIMEOUT_10_"
        "IMPLEMENTATION_REQUIRED_HISTORICAL_EVALUATION_FAIL_CLOSED"
    )
