from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "103-generation-3-owner-forward-return-measurement-policy-authority-freeze.json"
)
RESULT = Path("results/strategy_research/generation_3/historical_evaluation_result.json")


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("owner_measurement_policy_authority_identity")
    encoded = json.dumps(
        material, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_lineage_and_validation() -> None:
    d = _load()
    assert d["owner_measurement_policy_authority_identity"] == _identity(d)
    assert d["source_m102_submission_intake_identity"] == (
        "sha256:58b5c2a6de1eec088a58c4ffb3f0fbbe3ab41b7065f98c92a29fbaa2633f392d"
    )
    assert d["source_m101_contract_identity"] == (
        "sha256:8e354ce90bd64002f3edcd6c6d915be5207f8a043cbb316f4fde37b728b60fc1"
    )
    assert d["authority_class"] == "EXPLICIT_EX_ANTE_OWNER_MEASUREMENT_POLICY"
    assert all(d["scientific_validation"].values())


def test_exact_uniform_measurement_horizon_is_frozen() -> None:
    d = _load()
    assert d["exact_numeric_horizon"] == 10
    assert type(d["exact_numeric_horizon"]) is int
    assert d["unit"] == "M1_SOURCE_BARS_AND_MINUTES"
    assert d["bar_to_minute_conversion"] == "1_M1_SOURCE_BAR_EQUALS_1_MINUTE"
    assert d["forward_return_horizon_authority_frozen"] is True
    assert d["applies_uniformly_to_all_11_hypotheses"] is True
    assert d["generation3_family_size"] == 11


def test_scope_and_independence_are_explicit() -> None:
    d = _load()
    assert d["owner_horizon_controls_direction_sign"] is False
    assert d["owner_horizon_controls_statistical_significance"] is False
    assert d["owner_horizon_controls_profitability_target"] is False
    assert d["owner_horizon_is_execution_timeout"] is False
    assert d["owner_horizon_is_measurement_estimand_design_choice"] is True
    assert d["numerically_equal_to_execution_timeout_but_authority_independent"] is True
    assert d["direction_remains_data_derived_under_m95"] is True


def test_horizon_is_irreversible_and_cannot_be_retuned() -> None:
    d = _load()
    lock = d["irreversibility_lock"]
    assert lock["horizon_mutation_prohibited"] is True
    assert lock["alternative_horizon_comparison_prohibited"] is True
    assert lock["sensitivity_analysis_before_prospective_validation_prohibited"] is True
    assert lock["failed_direction_discovery_cannot_trigger_new_horizon"] is True
    assert lock["unresolved_hypothesis_cannot_trigger_new_horizon"] is True
    assert lock["unfavorable_sign_cannot_trigger_new_horizon"] is True


def test_freeze_remains_outcome_blind_and_runtime_closed() -> None:
    d = _load()
    assert d["runtime_invocation_authorized"] is False
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["forward_returns_materialized"] is False
    assert d["annual_conditional_effects_computed"] is False
    assert d["sign_flip_test_executed"] is False
    assert d["bh_correction_executed"] is False
    assert d["historical_strategy_pnl_computed"] is False
    assert d["generation3_historical_result_count"] == 0
    assert not RESULT.exists()
    assert d["terminal_disposition"] == (
        "EXPLICIT_EX_ANTE_OWNER_FORWARD_RETURN_MEASUREMENT_POLICY_"
        "FROZEN_RUNTIME_CONTRACT_REQUIRED"
    )
