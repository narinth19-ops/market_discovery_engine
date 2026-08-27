from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "99-generation-3-native-mechanistic-forward-return-horizon-authority-preflight.json"
)
RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("native_mechanistic_horizon_authority_preflight_identity")
    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_lineage_and_exact_family() -> None:
    d = _load()
    assert d["native_mechanistic_horizon_authority_preflight_identity"] == _identity(d)
    assert d["source_horizon_authority_readjudication_identity"] == (
        "sha256:20aab8e356532779f64cca92daf113eeac677d1e1df82a48ca0dff7fddf9f6af"
    )
    assert d["generation3_family_identity"] == (
        "sha256:17c97d579a9893cc5de86a073fd93d24dcd0dbc6150b9acbf14b3adb5be5721a"
    )
    assert len(d["hypothesis_semantics_inventory"]) == 11


def test_feature_timescales_are_bound_without_becoming_outcome_horizons() -> None:
    d = _load()
    inventory = {item["feature"]: item for item in d["feature_timescale_inventory"]}
    assert inventory["breakout_event_formation"]["timescale"] == "1_SOURCE_ROW"
    assert inventory["atr_normalization"]["timescale"] == "14_SOURCE_ROWS"
    assert inventory["range_compression_regime"]["timescale"] == "20_SOURCE_ROWS"
    assert inventory["parkinson_volatility_regime"]["timescale"] == "20_SOURCE_ROWS"
    assert inventory["pdh_distance_bucket"]["timescale"] == "PREVIOUS_CALENDAR_DAY"
    assert inventory["session"]["classification"] == "CALENDAR_CONTEXT"
    assert all(item["measurement_horizon_authority"] is False for item in inventory.values())


def test_mechanistic_admissibility_rule_is_strict() -> None:
    d = _load()
    rule = d["native_mechanistic_admissibility_test"]
    assert all(rule.values())
    assert d["hypothesis_specific_horizons_preregistered"] is False
    assert d["outcome_dependent_derivation_allowed"] is False
    assert d["execution_timeout_inheritance_allowed"] is False


def test_multiple_plausible_derivations_preclude_unique_authority() -> None:
    d = _load()
    derivations = d["candidate_mechanistic_derivations"]
    allowed = {
        "ADMISSIBLE_UNIQUE_MECHANISTIC_AUTHORITY",
        "PLAUSIBLE_BUT_NOT_UNIQUE",
        "NOT_SCIENTIFICALLY_JUSTIFIED",
        "EXECUTION_SEMANTICS_NOT_MEASUREMENT_SEMANTICS",
    }
    assert {item["classification"] for item in derivations} <= allowed
    assert sum(
        item["classification"] == "PLAUSIBLE_BUT_NOT_UNIQUE"
        for item in derivations
    ) >= 2
    assert not any(
        item["classification"] == "ADMISSIBLE_UNIQUE_MECHANISTIC_AUTHORITY"
        for item in derivations
    )
    assert d["unique_native_mechanistic_rule_exists"] is False
    assert d["selected_forward_return_horizon"] is None


def test_fail_closed_result_independence() -> None:
    d = _load()
    assert d["forward_return_outcomes_materialized"] is False
    assert d["annual_conditional_effects_computed"] is False
    assert d["sign_flip_test_executed"] is False
    assert d["bh_correction_executed"] is False
    assert d["historical_strategy_pnl_computed"] is False
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["direction_selected"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["owner_value_requested_by_this_artifact"] is False
    assert d["generation3_historical_result_count"] == 0
    assert not RESULT.exists()
    assert d["terminal_disposition"] == (
        "GENERATION3_NATIVE_MECHANISTIC_HORIZON_AUTHORITY_AMBIGUOUS"
    )
