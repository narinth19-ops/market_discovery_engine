from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path("docs/strategy-research/generation-3/106-generation-3-annual-support-complete-bh-family-authority.json")
RESULT = Path("results/strategy_research/generation_3/direction_discovery_result.json")

def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())

def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("annual_support_complete_bh_family_authority_identity")
    encoded = json.dumps(material, sort_keys=True, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()

def test_identity_and_lineage() -> None:
    d = _load()
    assert d["annual_support_complete_bh_family_authority_identity"] == _identity(d)
    assert d["source_m105_identity"] == "sha256:bf886ec62d3ba322833a2c6c824dde6dc918c24479996a21a6d06ebce5fc0633"

def test_all_ten_folds_are_required_for_evaluability() -> None:
    d = _load()
    support = d["annual_support_rule"]
    assert support["required_years"] == list(range(2016, 2026))
    assert support["required_supported_fold_count"] == 10
    assert support["zero_admissible_events_in_any_year"] == "NON_EVALUABLE_INCOMPLETE_FOLD_EVIDENCE"
    assert support["partial_fold_vector_sign_flip_prohibited"] is True

def test_sign_flip_receives_only_complete_ordered_vector() -> None:
    d = _load()
    rule = d["sign_flip_input_rule"]
    assert rule["order"] == list(range(2016, 2026))
    assert rule["input"] == "TEN_FINITE_ANNUAL_ARITHMETIC_MEANS"
    assert rule["event_level_sign_flip_prohibited"] is True
    assert rule["long_vs_short_comparison_prohibited"] is True

def test_non_evaluable_hypothesis_remains_in_complete_family() -> None:
    d = _load()
    family = d["complete_bh_family_rule"]
    assert family["family_size"] == 11
    assert family["every_frozen_hypothesis_has_one_bh_input"] is True
    assert family["non_evaluable_raw_p_value"] == 1.0
    assert family["non_evaluable_direction"] == "UNRESOLVED"
    assert family["non_evaluable_can_be_significant"] is False
    assert family["drop_non_evaluable_prohibited"] is True
    assert family["alpha"] == "0.05"

def test_policy_is_ex_ante_conservative_and_outcome_blind() -> None:
    d = _load()
    assert d["scientific_basis"] == "COMPLETE_FOLD_EVIDENCE_REQUIREMENT_AND_NULL_SAFE_COMPLETE_FAMILY_EMBEDDING"
    assert d["policy_selected_without_support_count_inspection"] is True
    assert d["runtime_invocation_authorized"] is False
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["forward_returns_materialized"] is False
    assert not RESULT.exists()
    assert d["terminal_disposition"] == "ANNUAL_SUPPORT_AND_COMPLETE_BH_FAMILY_AUTHORITY_FROZEN_RUNTIME_IMPLEMENTATION_REQUIRED"
