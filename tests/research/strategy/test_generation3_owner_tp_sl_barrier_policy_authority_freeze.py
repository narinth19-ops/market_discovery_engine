from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "127-generation-3-owner-tp-sl-barrier-policy-authority-freeze.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M123 = (
    "sha256:"
    "83142948d8c66314b2a4f18c04a7bd3a94fb43711ebbcbe3271ada344ba0cf7d"
)

M124 = (
    "sha256:"
    "f66ec99519ca072a09fd05e369f8310d4e839d55eaaac50f47ed02989bc899ec"
)

M125 = (
    "sha256:"
    "f0c34b133d0bf93bab615d6eb7b083fadab1698761c628dad3ddda646ae506ad"
)

M126 = (
    "sha256:"
    "8cef5c96a160a2741c3b21d65c8bb3de7954d17e988148b8542b8e7884482744"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop(
        "owner_tp_sl_barrier_policy_authority_freeze_identity"
    )

    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_complete_lineage() -> None:
    d = _load()

    assert (
        d["owner_tp_sl_barrier_policy_authority_freeze_identity"]
        == _identity(d)
    )

    assert d["source_m123_identity"] == M123
    assert d["source_m124_identity"] == M124
    assert d["source_m125_identity"] == M125
    assert d["source_m126_identity"] == M126


def test_authority_class_is_validated_and_frozen() -> None:
    d = _load()

    assert d["authority_class"] == (
        "GENERATION3_EXPLICIT_EX_ANTE_OWNER_TP_SL_BARRIER_POLICY"
    )

    assert d["authority_validation_status"] == "VALID"
    assert d["owner_policy_validated"] is True
    assert d["owner_policy_frozen"] is True
    assert d["barrier_values_selected"] is True
    assert d["barrier_values_frozen"] is True


def test_exact_barrier_values_are_frozen() -> None:
    d = _load()

    assert d["barrier_scale_unit"] == (
        "CONDITION_BAR_ATR14_MULTIPLE"
    )

    assert d["take_profit_atr_multiple"] == 1.25
    assert d["stop_loss_atr_multiple"] == 0.90

    assert d["take_profit_value_mutable"] is False
    assert d["stop_loss_value_mutable"] is False


def test_complete_qualified_family_scope_is_immutable() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5

    assert d["complete_family_applicability_validated"] is True
    assert d["hypothesis_specific_barrier_values_allowed"] is False
    assert d["hypothesis_specific_barrier_values_used"] is False


def test_submission_scientific_constraints_are_validated() -> None:
    d = _load()

    assert d["submission_scientifically_validated"] is True

    assert d["positive_finite_values_validated"] is True
    assert d["barrier_scale_unit_validated"] is True
    assert d["prospective_rationale_validated"] is True
    assert d["pre_evaluation_freeze_validated"] is True
    assert d["complete_family_scope_validated"] is True


def test_outcome_independence_is_validated() -> None:
    d = _load()

    assert d["historical_strategy_outcomes_used"] is False
    assert d["historical_strategy_pnl_used"] is False
    assert d["historical_excursion_statistics_used"] is False
    assert d["historical_barrier_hit_rates_used"] is False

    assert d["parameter_search_used"] is False
    assert d["alternative_barrier_comparison_used"] is False
    assert d["reward_risk_optimization_used"] is False

    assert d["direction_estimand_magnitude_used"] is False
    assert d["p_values_used"] is False
    assert d["bh_significance_used"] is False


def test_no_prior_generation_or_implementation_default_authority() -> None:
    d = _load()

    assert d["generation1_one_atr_used_as_authority"] is False
    assert d["prior_generation_barrier_inheritance_used"] is False
    assert d["implementation_one_atr_default_used_as_authority"] is False

    assert (
        d["numeric_equality_with_prior_generation_is_authority_evidence"]
        is False
    )


def test_post_freeze_irreversibility() -> None:
    d = _load()

    assert d["post_freeze_retuning_allowed"] is False
    assert d["post_outcome_barrier_mutation_allowed"] is False
    assert d["failed_historical_evaluation_may_trigger_new_barriers"] is False
    assert d["unfavorable_profitability_may_trigger_new_barriers"] is False
    assert d["alternative_barrier_search_after_freeze_allowed"] is False


def test_existing_execution_semantics_are_preserved() -> None:
    d = _load()

    assert d["entry_timestamp_semantics"] == (
        "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL"
    )
    assert d["entry_price_semantics"] == (
        "OPEN_OF_EXACT_FROZEN_ENTRY_INTERVAL"
    )

    assert d["same_bar_ambiguity_semantics"] == (
        "EXCLUDE_EXPLICITLY"
    )

    assert d["timeout_maximum_holding_horizon"] == 10
    assert d["timeout_unit"] == "bars"

    assert d["position_sizing_magnitude"] == 0.001
    assert d["broker_agnostic_cost_scenario_count"] == 6


def test_m127_does_not_itself_authorize_runtime_execution() -> None:
    d = _load()

    assert d["historical_evaluation_authorized_by_this_artifact"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["historical_strategy_pnl_computed"] is False

    assert d["fresh_historical_runtime_readjudication_required"] is True
    assert d["prior_m78_authorization_reusable"] is False

    assert not HISTORICAL.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_OWNER_TP_SL_BARRIER_POLICY_AUTHORITY_FROZEN_"
        "TP_1_25_ATR_SL_0_90_ATR_"
        "FRESH_HISTORICAL_RUNTIME_READJUDICATION_REQUIRED"
    )
