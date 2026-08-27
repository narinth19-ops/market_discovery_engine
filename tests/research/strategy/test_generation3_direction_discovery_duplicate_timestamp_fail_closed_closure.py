from __future__ import annotations
import hashlib, json
from pathlib import Path

ARTIFACT=Path("docs/strategy-research/generation-3/109-generation-3-direction-discovery-duplicate-timestamp-fail-closed-closure.json")
RESULT=Path("results/strategy_research/generation_3/direction_discovery_result.json")
HISTORICAL=Path("results/strategy_research/generation_3/historical_evaluation_result.json")
def _load(): return json.loads(ARTIFACT.read_text())
def _identity(d):
    m=dict(d);m.pop("duplicate_timestamp_fail_closed_closure_identity")
    return "sha256:"+hashlib.sha256(json.dumps(m,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def test_identity_lineage_and_duplicate_inventory() -> None:
    d=_load(); assert d["duplicate_timestamp_fail_closed_closure_identity"]==_identity(d)
    assert d["source_m108_identity"]=="sha256:1acc2a9758cd34379efc419df8bcd7a7f1a86a239b3cf49e91b55232ea735064"
    assert d["affected_years"]==[2019,2020,2021,2022,2023,2024,2025]
    assert d["duplicate_timestamp_count_per_affected_year"]==60
    assert d["duplicate_rows_per_affected_year"]==120
    assert d["global_duplicate_timestamp_count"]==420

def test_failure_precedes_outcome_materialization() -> None:
    d=_load(); assert d["failure_stage"]=="RAW_PRICE_STRUCTURAL_VALIDATION_BEFORE_EVENT_FORWARD_RETURN_LOOP"
    assert d["forward_returns_materialized"] is False
    assert d["annual_conditional_effects_computed"] is False
    assert d["sign_flip_test_executed"] is False
    assert d["bh_correction_executed"] is False
    assert d["direction_outcomes_inspected"] is False
    assert not RESULT.exists(); assert not HISTORICAL.exists()

def test_canonicalization_is_not_invented() -> None:
    d=_load(); assert d["automatic_deduplication_allowed"] is False
    assert d["first_or_last_row_selection_allowed"] is False
    assert d["required_next_authority"]=="RAW_PRICE_DUPLICATE_TIMESTAMP_CANONICALIZATION_AND_DST_FOLD_SEMANTICS"
    assert d["runtime_invocation_authorized"] is False
    assert d["terminal_disposition"]=="DIRECTION_DISCOVERY_FAIL_CLOSED_RAW_PRICE_DUPLICATE_TIMESTAMP_CANONICALIZATION_AUTHORITY_REQUIRED_OUTCOMES_UNINSPECTED"
