from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "124-generation-3-native-tp-sl-barrier-scientific-authority-adjudication.json"
)

HISTORICAL = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)

M122 = (
    "sha256:"
    "b4bdac9e06af070f93d7963ed702b347bc74abbfdd090892200625265c3ec440"
)

M123 = (
    "sha256:"
    "83142948d8c66314b2a4f18c04a7bd3a94fb43711ebbcbe3271ada344ba0cf7d"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop(
        "native_tp_sl_barrier_scientific_authority_adjudication_identity"
    )
    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_current_lineage() -> None:
    d = _load()

    assert (
        d[
            "native_tp_sl_barrier_scientific_authority_adjudication_identity"
        ]
        == _identity(d)
    )
    assert d["source_m122_identity"] == M122
    assert d["source_m123_identity"] == M123


def test_barrier_measurement_unit_is_known_but_not_numeric_value() -> None:
    d = _load()

    assert d["barrier_scale_unit"] == "CONDITION_BAR_ATR14_MULTIPLE"
    assert d["native_barrier_scale_quantity_available"] is True

    assert d["native_numerical_barrier_authority_available"] is False
    assert d["take_profit_atr_multiple"] is None
    assert d["stop_loss_atr_multiple"] is None


def test_atr14_does_not_imply_one_atr() -> None:
    d = _load()

    assert d["atr14_is_scale_normalizer"] is True
    assert d["atr14_implies_multiplier_one"] is False
    assert d["one_atr_is_native_scientific_authority"] is False


def test_no_unique_tp_sl_relationship_is_native() -> None:
    d = _load()

    assert d["native_tp_sl_symmetry_authority_available"] is False
    assert d["native_tp_sl_asymmetry_authority_available"] is False
    assert d["tp_sl_equality_scientifically_required"] is False

    assert d["unique_reward_risk_relationship_available"] is False


def test_direction_discovery_effect_size_cannot_select_barriers() -> None:
    d = _load()

    assert d["direction_discovery_estimand_may_select_barriers"] is False
    assert d["direction_strength_may_select_barriers"] is False
    assert d["direction_p_value_may_select_barriers"] is False
    assert d["bh_significance_may_select_barriers"] is False


def test_forward_return_horizon_does_not_determine_barrier_distance() -> None:
    d = _load()

    assert d["forward_return_measurement_horizon_minutes"] == 10
    assert d["forward_return_horizon_is_barrier_scale_authority"] is False

    assert d["execution_timeout_bars"] == 10
    assert d["execution_timeout_is_barrier_scale_authority"] is False


def test_feature_lookbacks_do_not_determine_barrier_multiple() -> None:
    d = _load()

    assert d["atr14_lookback_is_barrier_multiple_authority"] is False
    assert d["twenty_bar_state_windows_are_barrier_authority"] is False
    assert d["feature_timescales_determine_unique_barrier"] is False


def test_historical_excursion_analysis_is_not_admissible_for_this_freeze() -> None:
    d = _load()

    assert d["historical_mae_mfe_analysis_used"] is False
    assert d["historical_excursion_distribution_used"] is False
    assert d["historical_barrier_hit_rate_used"] is False

    assert d["historical_strategy_outcomes_may_create_authority"] is False


def test_generation1_and_implementation_defaults_remain_non_authoritative() -> None:
    d = _load()

    assert d["generation1_one_atr_inheritance_allowed"] is False
    assert d["implementation_one_atr_default_is_authority"] is False
    assert d["prior_generation_barrier_precedent_is_authority"] is False


def test_required_unblocking_authority_is_explicit_ex_ante_policy() -> None:
    d = _load()

    assert d["native_barrier_authority_status"] == (
        "NATIVE_SCALE_UNIT_AVAILABLE_NUMERICAL_AUTHORITY_UNAVAILABLE"
    )

    assert d["unblocking_authority_required"] == (
        "EXPLICIT_EX_ANTE_OWNER_OR_EXTERNAL_TP_SL_BARRIER_POLICY"
    )

    assert d["owner_or_external_value_selection_required"] is True


def test_existing_execution_state_is_preserved() -> None:
    d = _load()

    assert d["qualified_direction"] == "SHORT"
    assert d["qualified_hypothesis_count"] == 5

    assert d["entry_timestamp_status"] == "RESOLVED"
    assert d["entry_price_status"] == "RESOLVED"

    assert d["same_bar_ambiguity_treatment"] == "EXCLUDE_EXPLICITLY"
    assert d["timeout_bars"] == 10
    assert d["position_sizing_magnitude"] == 0.001


def test_historical_evaluation_remains_fail_closed() -> None:
    d = _load()

    assert d["historical_evaluation_authorized"] is False
    assert d["runtime_invocation_authorized"] is False

    assert d["tp_sl_values_frozen"] is False
    assert not HISTORICAL.exists()


def test_terminal_disposition() -> None:
    d = _load()

    assert d["terminal_disposition"] == (
        "GENERATION3_NATIVE_TP_SL_BARRIER_SCIENTIFIC_AUTHORITY_"
        "ADJUDICATED_SCALE_UNIT_AVAILABLE_NUMERICAL_AUTHORITY_UNAVAILABLE_"
        "EXPLICIT_EX_ANTE_OWNER_OR_EXTERNAL_POLICY_REQUIRED"
    )
