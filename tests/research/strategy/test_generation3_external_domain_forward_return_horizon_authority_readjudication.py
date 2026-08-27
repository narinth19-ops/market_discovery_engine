from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path(
    "docs/strategy-research/generation-3/"
    "100-generation-3-external-domain-forward-return-horizon-authority-readjudication.json"
)
RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("external_domain_horizon_authority_readjudication_identity")
    encoded = json.dumps(
        material,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_lineage() -> None:
    d = _load()
    assert d["external_domain_horizon_authority_readjudication_identity"] == _identity(d)
    assert d["source_native_mechanistic_preflight_identity"] == (
        "sha256:4d7cbd411235362e00a7060c727c03fd23d053f01a1a652dced6983e0ae7181d"
    )
    assert d["retrieval_date"] == "2026-08-27"


def test_admissibility_criteria_are_complete_and_ex_ante() -> None:
    d = _load()
    criteria = d["external_authority_admissibility_criteria"]
    assert len(criteria) == 8
    assert all(criteria.values())
    assert d["criteria_frozen_before_source_acceptance"] is True
    assert d["web_search_ranking_is_authority"] is False


def test_serious_sources_have_auditable_provenance_and_classification() -> None:
    d = _load()
    sources = d["serious_external_sources"]
    assert d["serious_external_source_count"] == len(sources)
    assert len(sources) >= 6
    allowed = {
        "ADMISSIBLE_EXTERNAL_DOMAIN_AUTHORITY",
        "INFORMATIVE_BUT_NON_UNIQUE",
        "DIFFERENT_SCIENTIFIC_QUANTITY",
        "INSUFFICIENTLY_APPLICABLE",
        "NON_AUTHORITATIVE",
    }
    quantities = {
        "FORWARD_RETURN_MEASUREMENT_WINDOW",
        "EVENT_RESPONSE_WINDOW",
        "INFORMATION_ABSORPTION_WINDOW",
        "EXECUTION_HOLDING_PERIOD",
        "FEATURE_LOOKBACK",
        "BAR_AGGREGATION_INTERVAL",
        "OTHER",
    }
    assert {item["classification"] for item in sources} <= allowed
    assert {item["temporal_quantity"] for item in sources} <= quantities
    assert all(item["title"] and item["authors_or_institution"] for item in sources)
    assert all(item["publication_year"] and item["stable_url"] for item in sources)


def test_literature_is_non_unique_and_not_family_wide() -> None:
    d = _load()
    assert d["admissible_external_domain_authority_count"] == 0
    assert d["unique_external_family_wide_horizon_exists"] is False
    assert d["candidate_numeric_windows_minutes"] == [5, 10, 15, 30, 60]
    assert d["selected_forward_return_horizon"] is None
    assert d["selected_forward_return_horizon_unit"] is None
    assert d["uniformly_applicable_to_all_11_hypotheses"] is False
    assert d["m1_conversion_performed"] is False
    assert d["owner_policy_is_final_remaining_admissible_path"] is True
    assert d["owner_value_requested_by_this_artifact"] is False


def test_result_independence_and_terminal_disposition() -> None:
    d = _load()
    assert d["forward_return_outcomes_materialized"] is False
    assert d["annual_conditional_effects_computed"] is False
    assert d["sign_flip_test_executed"] is False
    assert d["bh_correction_executed"] is False
    assert d["historical_strategy_pnl_computed"] is False
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["direction_selected"] is False
    assert d["runtime_invocation_authorized"] is False
    assert d["generation3_historical_result_count"] == 0
    assert not RESULT.exists()
    assert d["terminal_disposition"] == (
        "EXTERNAL_DOMAIN_FORWARD_RETURN_HORIZON_AUTHORITY_NON_UNIQUE"
    )
