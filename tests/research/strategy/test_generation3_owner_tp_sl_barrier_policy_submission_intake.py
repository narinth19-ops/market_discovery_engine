from __future__ import annotations

import hashlib
import json
from math import isfinite
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "126-generation-3-owner-tp-sl-barrier-policy-submission-intake.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M124 = (
    "sha256:"
    "f66ec99519ca072a09fd05e369f8310d4e839d55eaaac50f47ed02989bc899ec"
)

M125 = (
    "sha256:"
    "f0c34b133d0bf93bab615d6eb7b083fadab1698761c628dad3ddda646ae506ad"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop(
        "owner_tp_sl_barrier_policy_submission_intake_identity"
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
        d["owner_tp_sl_barrier_policy_submission_intake_identity"]
        == _identity(d)
    )

    assert d["source_m124_identity"] == M124
    assert d["source_m125_identity"] == M125


def test_submission_authority_class() -> None:
    d = _load()

    assert d["authority_class"] == (
        "GENERATION3_EXPLICIT_EX_ANTE_OWNER_TP_SL_BARRIER_POLICY"
    )

    assert d["submission_intaked"] is True
    assert d["submission_scientifically_validated"] is False
    assert d["barrier_values_frozen"] is False


def test_exact_owner_values_received() -> None:
    d = _load()

    assert d["barrier_scale_unit"] == (
        "CONDITION_BAR_ATR14_MULTIPLE"
    )

    tp = d["take_profit_atr_multiple"]
    sl = d["stop_loss_atr_multiple"]

    assert isinstance(tp, (int, float))
    assert isinstance(sl, (int, float))

    assert isfinite(tp)
    assert isfinite(sl)

    assert tp > 0
    assert sl > 0

    assert tp == 1.25
    assert sl == 0.90


def test_values_apply_to_complete_direction_qualified_family() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5

    assert d["complete_family_applicability_declaration"] is True
    assert d["hypothesis_specific_barrier_values_used"] is False


def test_owner_policy_provenance() -> None:
    d = _load()

    assert d["policy_owner_identity"] == (
        "MARKET_DISCOVERY_ENGINE_RESEARCH_OWNER"
    )

    assert d["policy_source_identity"] == (
        "GENERATION3_EXPLICIT_EX_ANTE_OWNER_TP_SL_BARRIER_POLICY_V1"
    )

    assert d["policy_provenance"] == (
        "Explicit Generation-3 owner barrier policy declared after "
        "direction qualification and before Generation-3 historical "
        "strategy evaluation; numerical values were not selected from "
        "historical strategy outcomes or alternative-barrier comparisons."
    )


def test_scientific_rationale_is_prospective() -> None:
    d = _load()

    assert d["scientific_rationale"] == (
        "Use a common volatility-normalized asymmetric barrier pair "
        "for the complete five-hypothesis SHORT family. "
        "Take-profit is set to 1.25 condition-bar ATR14 and stop-loss "
        "to 0.90 condition-bar ATR14 so that the primary experiment "
        "uses modest positive payoff asymmetry while remaining close "
        "to the local volatility scale. The pair is an explicit "
        "ex-ante owner design convention, not a claim that Generation-3 "
        "scientific structure uniquely determines these numbers."
    )

    assert d["rationale_is_prospective"] is True


def test_outcome_independence_declarations() -> None:
    d = _load()

    assert d["historical_strategy_outcomes_not_used_declaration"] is True
    assert d["historical_excursion_statistics_not_used_declaration"] is True
    assert d["historical_barrier_hit_rates_not_used_declaration"] is True
    assert d["parameter_search_not_used_declaration"] is True

    assert d["direction_estimand_magnitude_not_used_declaration"] is True
    assert d["p_values_not_used_declaration"] is True
    assert d["bh_significance_not_used_declaration"] is True


def test_no_prior_generation_or_default_inheritance() -> None:
    d = _load()

    assert (
        d[
            "prior_generation_barrier_values_not_used_as_authority_declaration"
        ]
        is True
    )

    assert (
        d[
            "implementation_defaults_not_used_as_authority_declaration"
        ]
        is True
    )

    assert d["generation1_one_atr_inherited"] is False
    assert d["implementation_one_atr_default_inherited"] is False


def test_no_search_or_retuning_authorized() -> None:
    d = _load()

    assert d["alternative_barrier_comparison_used"] is False
    assert d["reward_risk_optimization_used"] is False
    assert d["tp_sl_parameter_search_used"] is False

    assert d["post_submission_retuning_allowed"] is False


def test_submission_precedes_historical_evaluation() -> None:
    d = _load()

    assert d["pre_evaluation_freeze_declaration"] is True
    assert d["historical_strategy_pnl_computed"] is False
    assert d["historical_evaluation_authorized"] is False

    assert not HISTORICAL.exists()


def test_submission_is_not_final_authority_freeze() -> None:
    d = _load()

    assert d["submission_scientifically_validated"] is False
    assert d["barrier_values_selected"] is True
    assert d["barrier_values_frozen"] is False
    assert d["runtime_invocation_authorized"] is False


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_OWNER_TP_SL_BARRIER_POLICY_SUBMISSION_INTAKED_"
        "TP_1_25_ATR_SL_0_90_ATR_"
        "SCIENTIFIC_VALIDATION_AND_AUTHORITY_FREEZE_REQUIRED"
    )
