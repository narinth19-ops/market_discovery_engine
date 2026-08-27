from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path("docs/strategy-research/generation-3/142-generation-3-historical-occurrence-atr-source-lineage-authority.json")
RESULT = Path("results/strategy_research/generation_3/historical_evaluation_result.json")
M139 = Path("docs/strategy-research/generation-3/139-generation-3-fresh-historical-runtime-execution-authorization.json")

def _load(path: Path) -> dict[str, object]:
    return json.loads(path.read_text())

def _identity(document: dict[str, object]) -> str:
    material = dict(document)
    material.pop("historical_occurrence_atr_source_lineage_authority_identity")
    encoded = json.dumps(material, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()

def test_identity_and_exact_frozen_family() -> None:
    d = _load(ARTIFACT)
    assert d["historical_occurrence_atr_source_lineage_authority_identity"] == _identity(d)
    assert d["source_m141_identity"] == "sha256:7eec82dabf8780250f04fd5448714391702ed33dc18dc3cbc75b3a4be87ccf19"
    assert [x["hypothesis_id"] for x in d["source_lineage_bindings"]] == [
        "G3_DESIGN_02_V1", "G3_DESIGN_04_V1", "G3_DESIGN_07_V1",
        "G3_DESIGN_08_V1", "G3_DESIGN_10_V1",
    ]
    assert d["strategy_scope"] == "DIRECTION_QUALIFIED_GENERATION3_FAMILY"
    assert d["direction"] == "SHORT"
    assert d["hypothesis_count"] == 5

def test_exact_occurrence_rule_uses_frozen_registry_predicates() -> None:
    d = _load(ARTIFACT)
    rule = d["occurrence_authority"]
    assert rule["membership"] == "M97_M104_EXACT_EQUALITY_CONJUNCTION_OF_COMPLETE_G3_REGISTRY_RECORD"
    assert rule["timestamp"] == "AUTHORIZED_OBSERVATION_ROW_TIMESTAMP"
    assert rule["years"] == list(range(2016, 2026))
    assert rule["deduplication"] == "PROHIBITED"
    assert rule["parent_candidate_predicates_added"] is False
    assert rule["one_occurrence_per_matching_authorized_observation_row"] is True

def test_atr14_is_bound_to_condition_row_and_invalid_value_fails_closed() -> None:
    d = _load(ARTIFACT)
    atr = d["atr14_authority"]
    assert atr["source"] == "AUTHORIZED_OBSERVATION_ROW_ATR_COLUMN"
    assert atr["semantic_identity"] == "CONDITION_BAR_ATR14"
    assert atr["entry_bar_atr_use_allowed"] is False
    assert atr["recomputation_allowed"] is False
    assert atr["missing_nonfinite_or_nonpositive_behavior"] == "FAIL_COMPLETE_INGRESS_MATERIALIZATION_CLOSED"

def test_parent_ancestry_is_proven_irrelevant_to_membership() -> None:
    d = _load(ARTIFACT)
    lineage = d["source_lineage_rule"]
    assert lineage["runtime_scientific_unit"] == "FROZEN_G3_CANONICAL_HYPOTHESIS"
    assert lineage["parent_candidate_is_runtime_membership_authority"] is False
    assert lineage["parent_choice_required"] is False
    assert lineage["source_edge_id"] == "FROZEN_CANONICAL_CLUSTER_ID"
    assert lineage["source_candidate_identity"] == "SHA256_OF_CANONICAL_JSON_FROZEN_G3_REGISTRY_RECORD"

def test_no_runtime_or_authorization_consumption() -> None:
    d = _load(ARTIFACT)
    m139 = _load(M139)
    assert d["runtime_ingress_implemented"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["m139_authorization_consumed"] is False
    assert m139["actual_runtime_invocation_performed"] is False
    assert d["historical_pnl_inspected"] is False
    assert d["trade_counts_inspected"] is False
    assert not RESULT.exists()
    assert d["terminal_disposition"] == "GENERATION3_HISTORICAL_OCCURRENCE_ATR_SOURCE_LINEAGE_AUTHORITY_FROZEN_RUNTIME_INGRESS_IMPLEMENTATION_REQUIRED"
