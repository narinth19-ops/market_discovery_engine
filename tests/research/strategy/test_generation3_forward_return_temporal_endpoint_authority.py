from __future__ import annotations

import hashlib
import json
from pathlib import Path


ARTIFACT = Path("docs/strategy-research/generation-3/105-generation-3-forward-return-temporal-endpoint-authority.json")
RESULT = Path("results/strategy_research/generation_3/direction_discovery_result.json")


def _load() -> dict[str, object]:
    return json.loads(ARTIFACT.read_text())


def _identity(d: dict[str, object]) -> str:
    material = dict(d)
    material.pop("temporal_endpoint_authority_identity")
    encoded = json.dumps(material, sort_keys=True, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_identity_and_authority_precedence() -> None:
    d = _load()
    assert d["temporal_endpoint_authority_identity"] == _identity(d)
    assert d["source_m104_identity"] == "sha256:0e8e8639f55e09c21d6fe8496ff7154b3d70bb0907f809d37f29e14ed10abdc4"
    assert d["adjudication_basis"] == "LATEST_EXPLICIT_OWNER_MEASUREMENT_POLICY_AND_M101_CONVERSION_CONTRACT"


def test_endpoint_must_satisfy_row_and_elapsed_time() -> None:
    d = _load()
    rule = d["endpoint_rule"]
    assert rule["row_offset"] == 10
    assert rule["elapsed_minutes"] == 10
    assert rule["required_timestamp"] == "EVENT_TIMESTAMP_PLUS_EXACTLY_10_MINUTES"
    assert rule["both_row_offset_and_elapsed_time_must_hold"] is True
    assert rule["gap_crossing_allowed"] is False
    assert rule["missing_endpoint_behavior"] == "EVENT_FORWARD_RETURN_INADMISSIBLE_FAIL_CLOSED"


def test_cross_year_lookup_is_endpoint_only() -> None:
    d = _load()
    cross = d["cross_year_rule"]
    assert cross["allowed"] is True
    assert cross["scientific_reason"] == "CONTINUOUS_MEASUREMENT_HORIZON_ACROSS_FILESYSTEM_PARTITIONS"
    assert cross["fold_label"] == "EVENT_TIMESTAMP_CALENDAR_YEAR"
    assert cross["endpoint_supplier_becomes_direction_fold"] is False
    assert cross["year_2026_direction_outcomes_allowed"] is False
    assert cross["year_2026_raw_sha256"] == "sha256:87d4c1da41d85923199744ca962ba015d54ee609bcf8882310770074dc5393d4"


def test_structural_fail_closed_conditions() -> None:
    d = _load()
    assert set(d["fail_closed_conditions"]) == {
        "EVENT_TIMESTAMP_ABSENT",
        "DUPLICATE_RAW_TIMESTAMP",
        "NON_MONOTONIC_RAW_TIMESTAMPS",
        "NONFINITE_OR_MISSING_CLOSE",
        "ROW_PLUS_10_UNAVAILABLE",
        "ROW_PLUS_10_TIMESTAMP_NOT_EVENT_PLUS_10_MINUTES",
    }


def test_no_outcomes_or_runtime() -> None:
    d = _load()
    assert d["runtime_invocation_authorized"] is False
    assert d["direction_outcomes_inspected_by_this_artifact"] is False
    assert d["forward_returns_materialized"] is False
    assert d["generation3_historical_result_count"] == 0
    assert not RESULT.exists()
    assert d["terminal_disposition"] == "FORWARD_RETURN_TEMPORAL_ENDPOINT_AUTHORITY_FROZEN_ANNUAL_SUPPORT_BH_AUTHORITY_REQUIRED"
