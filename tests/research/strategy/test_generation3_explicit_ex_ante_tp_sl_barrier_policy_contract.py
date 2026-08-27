from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "123-generation-3-explicit-ex-ante-tp-sl-barrier-policy-contract.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M122 = (
    "sha256:"
    "b4bdac9e06af070f93d7963ed702b347bc74abbfdd090892200625265c3ec440"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("explicit_ex_ante_tp_sl_barrier_policy_contract_identity")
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
        d["explicit_ex_ante_tp_sl_barrier_policy_contract_identity"]
        == _identity(d)
    )
    assert d["source_m122_identity"] == M122


def test_policy_governs_only_barrier_scale() -> None:
    d = _load()

    assert d["governed_execution_fields"] == [
        "take_profit_atr_multiple",
        "stop_loss_atr_multiple",
    ]

    assert d["direction_governed_by_this_policy"] is False
    assert d["entry_semantics_governed_by_this_policy"] is False
    assert d["timeout_governed_by_this_policy"] is False
    assert d["position_sizing_governed_by_this_policy"] is False


def test_admissible_submission_schema_is_exact() -> None:
    d = _load()

    assert d["required_submission_fields"] == [
        "take_profit_atr_multiple",
        "stop_loss_atr_multiple",
        "scientific_rationale",
    ]

    assert d["take_profit_value_type"] == "POSITIVE_FINITE_NUMBER"
    assert d["stop_loss_value_type"] == "POSITIVE_FINITE_NUMBER"
    assert d["barrier_scale_unit"] == "CONDITION_BAR_ATR14_MULTIPLE"


def test_one_common_policy_applies_to_all_qualified_hypotheses() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5

    assert d["hypothesis_specific_barrier_values_allowed"] is False
    assert d["single_common_tp_multiple_required"] is True
    assert d["single_common_sl_multiple_required"] is True


def test_symmetric_or_asymmetric_positive_values_are_structurally_admissible() -> None:
    d = _load()

    assert d["tp_sl_equality_required"] is False
    assert d["positive_asymmetric_values_allowed"] is True

    assert d["range_submission_allowed"] is False
    assert d["candidate_value_list_allowed"] is False
    assert d["conditional_value_rule_allowed"] is False


def test_required_rationale_is_prospective_and_scientific() -> None:
    d = _load()

    assert d["scientific_rationale_required"] is True
    assert d["rationale_must_predate_historical_evaluation"] is True

    assert d["profitability_rationale_allowed"] is False
    assert d["backtest_result_rationale_allowed"] is False
    assert d["direction_strength_rationale_allowed"] is False


def test_forbidden_selection_methods() -> None:
    d = _load()

    assert d["tp_sl_parameter_search_allowed"] is False
    assert d["reward_risk_optimization_allowed"] is False
    assert d["historical_profitability_comparison_allowed"] is False
    assert d["alternative_barrier_comparison_allowed"] is False
    assert d["post_outcome_retuning_allowed"] is False


def test_submission_does_not_inherit_generation1_defaults() -> None:
    d = _load()

    assert d["generation1_one_atr_default_is_authority"] is False
    assert d["implementation_one_atr_default_is_authority"] is False
    assert d["prior_generation_barrier_inheritance_allowed"] is False


def test_contract_does_not_select_values() -> None:
    d = _load()

    assert d["take_profit_atr_multiple"] is None
    assert d["stop_loss_atr_multiple"] is None

    assert d["owner_value_requested_by_this_artifact"] is False
    assert d["barrier_values_frozen"] is False


def test_historical_evaluation_remains_closed() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["runtime_invocation_authorized"] is False
    assert not HISTORICAL.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "EXPLICIT_EX_ANTE_TP_SL_BARRIER_POLICY_CONTRACT_FROZEN_"
        "OWNER_OR_EXTERNAL_VALUES_REQUIRED"
    )
