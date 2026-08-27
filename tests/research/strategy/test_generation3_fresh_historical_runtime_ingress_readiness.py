from __future__ import annotations

import hashlib
import json
from pathlib import Path

ARTIFACT = Path("docs/strategy-research/generation-3/141-generation-3-fresh-historical-runtime-ingress-readiness.json")
RESULT = Path("results/strategy_research/generation_3/historical_evaluation_result.json")
LINEAGE = Path("results/focused_candidate_pattern_lineage_eb058bf_20260727T024424Z/focused_validated_edge_candidate_pattern_lineage.csv")

def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())

def _identity(document: dict[str, object]) -> str:
    material = dict(document)
    material.pop("fresh_historical_runtime_ingress_readiness_identity")
    encoded = json.dumps(material, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()

def test_identity_and_direct_lineage_authority_are_byte_bound() -> None:
    d = _load()
    assert d["fresh_historical_runtime_ingress_readiness_identity"] == _identity(d)
    assert d["source_m139_identity"] == "sha256:793358790e58db93abcbf76e5a26ef4886dfe63237d298f3a795b6dc877f4f91"
    assert d["lineage_csv_identity"] == "sha256:" + hashlib.sha256(LINEAGE.read_bytes()).hexdigest()

def test_exact_frozen_five_are_adjudicated() -> None:
    d = _load()
    assert [row["hypothesis_id"] for row in d["lineage_adjudication"]] == [
        "G3_DESIGN_02_V1", "G3_DESIGN_04_V1", "G3_DESIGN_07_V1",
        "G3_DESIGN_08_V1", "G3_DESIGN_10_V1",
    ]
    assert [row["selected_parent_count"] for row in d["lineage_adjudication"]] == [8, 2, 12, 37, 21]
    assert all(row["exact_candidate_equals_pattern_count"] == 0 for row in d["lineage_adjudication"])

def test_membership_lineage_is_not_occurrence_authority() -> None:
    d = _load()
    assert d["lineage_semantics"] == "NORMALIZED_PATTERN_SUBSET_OF_NORMALIZED_CANDIDATE"
    assert d["lineage_loaded_observations"] is False
    assert d["lineage_defines_occurrence_timestamps"] is False
    assert d["lineage_defines_condition_bar_atr14"] is False
    assert d["lineage_selects_unique_parent_per_hypothesis"] is False
    assert d["deterministic_runtime_occurrence_construction_authorized"] is False

def test_fail_closed_preserves_m139_and_result_absence() -> None:
    d = _load()
    assert d["m139_authorization_consumed"] is False
    assert d["historical_runtime_invoked"] is False
    assert d["historical_pnl_inspected"] is False
    assert d["trade_counts_inspected"] is False
    assert d["runtime_invocation_authorized"] is False
    assert not RESULT.exists()
    assert d["terminal_disposition"] == "FRESH_HISTORICAL_RUNTIME_INGRESS_BLOCKED_LINEAGE_MEMBERSHIP_NOT_OCCURRENCE_AUTHORITY"
