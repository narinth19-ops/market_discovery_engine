from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "102-generation-3-owner-forward-return-measurement-policy-submission-intake.json"
)
RESULT = Path(
    "results/strategy_research/generation_3/historical_evaluation_result.json"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("owner_measurement_policy_submission_intake_identity")
    encoded = json.dumps(
        material, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_lineage_and_complete_submission() -> None:
    d = _load()
    assert d["owner_measurement_policy_submission_intake_identity"] == _identity(d)
    assert d["source_m101_contract_identity"] == (
        "sha256:8e354ce90bd64002f3edcd6c6d915be5207f8a043cbb316f4fde37b728b60fc1"
    )
    assert d["authority_class"] == "EXPLICIT_EX_ANTE_OWNER_MEASUREMENT_POLICY"
    assert d["submission_fields_complete"] is True


def test_exact_horizon_and_rationale_are_intaked_without_interpretive_mutation() -> None:
    d = _load()
    assert d["exact_numeric_horizon"] == 10
    assert type(d["exact_numeric_horizon"]) is int
    assert d["unit"] == "M1_SOURCE_BARS_AND_MINUTES"
    assert d["bar_to_minute_conversion"] == "1_M1_SOURCE_BAR_EQUALS_1_MINUTE"
    assert d["scientific_rationale"] == (
        "Measure a near-event forward price response over a fixed 10-minute horizon, "
        "allowing conditional market-state effects sufficient time to manifest while "
        "limiting contamination from subsequent market-state transitions. The horizon "
        "is an ex-ante measurement-design choice selected before any Generation-3 "
        "direction outcomes were inspected."
    )
    assert d["direction_outcomes_not_inspected_declaration"] is True


def test_submission_is_measurement_only_and_family_uniform() -> None:
    d = _load()
    assert d["owner_horizon_controls_direction_sign"] is False
    assert d["owner_horizon_controls_statistical_significance"] is False
    assert d["owner_horizon_controls_profitability_target"] is False
    assert d["owner_horizon_is_execution_timeout"] is False
    assert d["owner_horizon_is_measurement_estimand_design_choice"] is True
    assert d["applies_uniformly_to_all_11_hypotheses"] is True
    assert d["numerically_equal_to_execution_timeout_but_authority_independent"] is True


def test_intake_does_not_freeze_or_invoke_runtime() -> None:
    d = _load()
    assert d["submission_intaked"] is True
    assert d["submission_scientifically_validated"] is False
    assert d["forward_return_horizon_authority_frozen"] is False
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
        "OWNER_FORWARD_RETURN_MEASUREMENT_POLICY_SUBMISSION_INTAKED_"
        "SCIENTIFIC_VALIDATION_REQUIRED"
    )
