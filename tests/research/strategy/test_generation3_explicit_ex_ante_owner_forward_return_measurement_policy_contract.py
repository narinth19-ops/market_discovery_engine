from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "101-generation-3-explicit-ex-ante-owner-forward-return-measurement-policy-contract.json"
)
RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("owner_measurement_policy_contract_identity")
    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_lineage_and_authority_class() -> None:
    d = _load()
    assert d["owner_measurement_policy_contract_identity"] == _identity(d)
    assert d["source_external_domain_readjudication_identity"] == (
        "sha256:9d098f7273b47f43018a3ed347fa9cc5f55a2391067ed66d6e50ce3904436c18"
    )
    assert d["authority_class"] == "EXPLICIT_EX_ANTE_OWNER_MEASUREMENT_POLICY"


def test_allowed_input_is_exactly_one_positive_integer_m1_horizon() -> None:
    d = _load()
    domain = d["allowed_horizon_domain"]
    assert domain["cardinality"] == "EXACTLY_ONE"
    assert domain["numeric_type"] == "POSITIVE_INTEGER"
    assert domain["minimum_inclusive"] == 1
    assert domain["unit"] == "M1_SOURCE_BARS_AND_MINUTES"
    assert domain["conversion"] == "1_M1_SOURCE_BAR_EQUALS_1_MINUTE"
    assert domain["ranges_allowed"] is False
    assert domain["lists_allowed"] is False
    assert domain["alternatives_allowed"] is False
    assert domain["conditional_horizons_allowed"] is False
    assert domain["hypothesis_specific_horizons_allowed"] is False
    assert d["selected_forward_return_horizon"] is None
    assert d["automated_default_horizon"] is None
    assert d["fallback_horizon"] is None
    assert d["numeric_examples_in_contract"] == []


def test_measurement_scope_does_not_control_direction_or_execution() -> None:
    d = _load()
    assert d["owner_horizon_controls_direction_sign"] is False
    assert d["owner_horizon_controls_statistical_significance"] is False
    assert d["owner_horizon_controls_profitability_target"] is False
    assert d["owner_horizon_is_execution_timeout"] is False
    assert d["owner_horizon_is_measurement_estimand_design_choice"] is True
    assert d["complete_family_applicability_required"] is True
    assert d["generation3_family_size"] == 11


def test_future_submission_provenance_and_rationale_requirements() -> None:
    d = _load()
    fields = set(d["future_numeric_owner_policy_required_fields"])
    assert fields == {
        "authority_class",
        "owner_policy_declaration_timestamp",
        "exact_numeric_horizon",
        "unit",
        "scientific_rationale",
        "source_m101_contract_identity",
        "frozen_generation3_family_identity",
        "frozen_m95_protocol_identity",
        "direction_outcomes_not_inspected_declaration",
    }
    assert d["scientific_rationale_required"] is True
    assert d["rationale_may_reference_prospective_design_only"] is True
    assert d["rationale_may_reference_historical_g3_results"] is False


def test_irreversibility_and_m95_direction_rule_are_preserved() -> None:
    d = _load()
    lock = d["post_freeze_irreversibility"]
    assert all(lock.values())
    assert d["m95_direction_rule_unchanged"] is True
    assert d["direction_remains_data_derived"] is True


def test_result_independence_and_terminal_disposition() -> None:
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
        "EXPLICIT_EX_ANTE_OWNER_FORWARD_RETURN_MEASUREMENT_"
        "POLICY_CONTRACT_FROZEN_VALUE_REQUIRED"
    )
