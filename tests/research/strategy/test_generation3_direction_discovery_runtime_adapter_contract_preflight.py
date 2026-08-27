from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "104-generation-3-direction-discovery-runtime-adapter-contract-preflight.json"
)
RESULT = Path("results/strategy_research/generation_3/direction_discovery_result.json")


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("runtime_adapter_contract_preflight_identity")
    encoded = json.dumps(material, sort_keys=True, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_locked_lineage() -> None:
    d = _load()
    assert d["runtime_adapter_contract_preflight_identity"] == _identity(d)
    assert d["source_m95_identity"] == "sha256:11626f76ba05eb2510c03de767da0bc93f5fa5255f70c95771ad13da3538f3db"
    assert d["source_m97_identity"] == "sha256:c2e5ddf97defb566fcbce6f5dbfb0da1d3b6b6f5cb99b73bb690c85ef658e337"
    assert d["source_m103_identity"] == "sha256:5450e8301ea89e17489a4e513418be2bf23ce7270f79148b6f76c3413cb3f34f"


def test_membership_order_and_sources_are_frozen() -> None:
    d = _load()
    membership = d["event_membership"]
    assert membership["operator"] == "EXACT_EQUALITY_CONJUNCTION"
    assert membership["registry_predicates_only"] is True
    assert membership["outcome_or_execution_influence_prohibited"] is True
    assert membership["hypothesis_processing_order"] == [f"G3_DESIGN_{i:02d}_V1" for i in range(1, 12)]
    assert d["observation_sources"]["outcome_value_use_prohibited"] is True
    assert d["observation_sources"]["calibration_2015_is_direction_fold"] is False


def test_resolved_measurement_and_aggregation_semantics() -> None:
    d = _load()
    join = d["raw_price_join"]
    assert join["entry"] == "EXACT_RAW_CLOSE_AT_EVENT_TIMESTAMP"
    assert join["return_formula"] == "(FUTURE_CLOSE-ENTRY_CLOSE)/ENTRY_CLOSE"
    assert join["horizon_value"] == 10
    assert join["duplicate_or_nonmonotonic_or_nonfinite_behavior"] == "FAIL_CLOSED"
    annual = d["annual_aggregation"]
    assert annual["folds"] == list(range(2016, 2026))
    assert annual["event_weighting"] == "EQUAL"
    assert annual["clipping_or_winsorization"] == "PROHIBITED"
    assert annual["overlap_suppression"] == "PROHIBITED"
    assert annual["strategy_execution_constraints"] == "PROHIBITED"


def test_scientific_ambiguities_fail_closed() -> None:
    d = _load()
    assert d["source_bar_temporal_semantics"]["status"] == "MATERIALLY_AMBIGUOUS"
    assert d["source_bar_temporal_semantics"]["silent_equivalence_prohibited"] is True
    assert d["annual_support_and_bh_semantics"]["incomplete_fold_status"] == "UNSUPPORTED"
    assert d["annual_support_and_bh_semantics"]["non_evaluable_bh_family_treatment"] == "UNRESOLVED"
    assert d["unresolved_scientific_authorities"] == [
        "SOURCE_BAR_VERSUS_ELAPSED_MINUTE_AND_CROSS_YEAR_ENDPOINT_SEMANTICS",
        "NON_EVALUABLE_HYPOTHESIS_COMPLETE_BH_FAMILY_SEMANTICS",
    ]


def test_destination_and_schema_are_preflighted_without_result() -> None:
    d = _load()
    destination = d["result_destination"]
    assert destination["path"] == "results/strategy_research/generation_3/direction_discovery_result.json"
    assert destination["no_overwrite"] is True
    assert destination["one_shot_materialization"] is True
    assert d["result_schema"]["family_size"] == 11
    assert d["result_schema"]["claim_boundary"] == "HISTORICAL_DIRECTION_DISCOVERY_CALIBRATION_NOT_INDEPENDENT_VALIDATION"
    assert not RESULT.exists()


def test_no_production_outcome_exposure_or_authorization() -> None:
    d = _load()
    assert d["runtime_invocation_authorized"] is False
    assert d["production_forward_returns_materialized"] is False
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["annual_conditional_effects_computed"] is False
    assert d["sign_flip_test_executed"] is False
    assert d["bh_correction_executed"] is False
    assert d["generation3_historical_result_count"] == 0
    assert d["terminal_disposition"] == "DIRECTION_DISCOVERY_RUNTIME_ADAPTER_CONTRACT_PREFLIGHT_BLOCKED_SCIENTIFIC_AUTHORITIES_REQUIRED"
