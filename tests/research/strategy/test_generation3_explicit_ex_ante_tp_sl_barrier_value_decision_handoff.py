from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "125-generation-3-explicit-ex-ante-tp-sl-barrier-value-decision-handoff.json"
)

M123 = (
    "sha256:"
    "83142948d8c66314b2a4f18c04a7bd3a94fb43711ebbcbe3271ada344ba0cf7d"
)

M124 = (
    "sha256:"
    "f66ec99519ca072a09fd05e369f8310d4e839d55eaaac50f47ed02989bc899ec"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop(
        "explicit_ex_ante_tp_sl_barrier_value_decision_handoff_identity"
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
            "explicit_ex_ante_tp_sl_barrier_value_decision_handoff_identity"
        ]
        == _identity(d)
    )

    assert d["source_m123_identity"] == M123
    assert d["source_m124_identity"] == M124


def test_authority_class_and_scope() -> None:
    d = _load()

    assert d["required_authority_class"] == (
        "GENERATION3_EXPLICIT_EX_ANTE_OWNER_OR_EXTERNAL_TP_SL_BARRIER_POLICY"
    )

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5

    assert d["complete_family_applicability_required"] is True
    assert d["hypothesis_specific_barrier_values_allowed"] is False


def test_barrier_scale_unit_is_frozen() -> None:
    d = _load()

    assert d["barrier_scale_unit"] == (
        "CONDITION_BAR_ATR14_MULTIPLE"
    )

    assert d["atr14_is_scale_unit_only"] is True
    assert d["atr14_implies_multiplier_one"] is False


def test_exact_numeric_submission_domain() -> None:
    d = _load()

    domain = d["allowed_numeric_submission_domain"]

    assert domain["take_profit"] == (
        "EXACTLY_ONE_POSITIVE_FINITE_NUMBER"
    )
    assert domain["stop_loss"] == (
        "EXACTLY_ONE_POSITIVE_FINITE_NUMBER"
    )

    assert domain["range_submission_allowed"] is False
    assert domain["candidate_list_allowed"] is False
    assert domain["conditional_rule_allowed"] is False
    assert domain["hypothesis_specific_values_allowed"] is False


def test_required_owner_or_external_submission_fields() -> None:
    d = _load()

    assert d["required_submission_fields"] == [
        "authority_class",
        "policy_owner_or_issuer_identity",
        "policy_source_identity",
        "policy_provenance",
        "effective_date_or_validity_period",
        "take_profit_atr_multiple",
        "stop_loss_atr_multiple",
        "scientific_rationale",
        "complete_family_applicability_declaration",
        "historical_strategy_outcomes_not_used_declaration",
        "historical_excursion_statistics_not_used_declaration",
        "parameter_search_not_used_declaration",
        "prior_generation_barrier_values_not_used_as_authority_declaration",
        "implementation_defaults_not_used_as_authority_declaration",
        "pre_evaluation_freeze_declaration",
    ]


def test_scientific_rationale_constraints() -> None:
    d = _load()

    assert d["scientific_rationale_required"] is True
    assert d["rationale_must_be_prospective"] is True

    assert d["profitability_rationale_allowed"] is False
    assert d["backtest_result_rationale_allowed"] is False
    assert d["historical_mae_mfe_rationale_allowed"] is False
    assert d["historical_barrier_hit_rate_rationale_allowed"] is False
    assert d["direction_strength_rationale_allowed"] is False
    assert d["p_value_rationale_allowed"] is False
    assert d["bh_significance_rationale_allowed"] is False
    assert d["reward_risk_optimization_allowed"] is False


def test_no_parameter_search_or_alternative_comparison() -> None:
    d = _load()

    assert d["tp_sl_parameter_search_allowed"] is False
    assert d["alternative_barrier_comparison_allowed"] is False
    assert d["historical_profitability_comparison_allowed"] is False
    assert d["post_outcome_retuning_allowed"] is False


def test_no_prior_generation_or_default_authority() -> None:
    d = _load()

    assert d["generation1_one_atr_is_authority"] is False
    assert d["prior_generation_barrier_inheritance_allowed"] is False
    assert d["implementation_one_atr_default_is_authority"] is False

    assert d["numeric_equality_with_prior_generation_is_authority_evidence"] is False


def test_no_barrier_values_selected_by_handoff() -> None:
    d = _load()

    assert d["take_profit_atr_multiple"] is None
    assert d["stop_loss_atr_multiple"] is None

    assert d["barrier_values_selected"] is False
    assert d["barrier_values_frozen"] is False


def test_historical_evaluation_remains_closed() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["historical_strategy_pnl_computed"] is False
    assert d["historical_strategy_outcomes_inspected_by_this_artifact"] is False

    assert not Path(
        "results/strategy_research/generation_3/"
        "historical_evaluation_result.json"
    ).exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_EXPLICIT_EX_ANTE_TP_SL_BARRIER_VALUE_DECISION_"
        "HANDOFF_FROZEN_OWNER_OR_EXTERNAL_NUMERICAL_SUBMISSION_REQUIRED"
    )
