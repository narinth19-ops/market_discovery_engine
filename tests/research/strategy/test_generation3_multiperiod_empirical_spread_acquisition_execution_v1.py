import hashlib
import json
from pathlib import Path


AUTHORITY = Path("docs/strategy-research/generation-3/151-generation-3-multiperiod-empirical-spread-acquisition-authority-v1.json")
RESULT = Path("results/strategy_research/generation_3/152-generation-3-multiperiod-empirical-spread-acquisition-execution-v1.json")
MANIFEST = Path("data/external/generation3/empirical_spread/multiperiod_v1/acquisition_manifest.jsonl")
GROSS = Path("results/strategy_research/generation_3/historical_evaluation_result_corrective_v1.json")
CONCLUSION = Path("results/strategy_research/generation_3/gross_property_conclusion_corrective_v1.json")
AUTHORITY_ID = "sha256:0ada10f38853f9cb7b3d2868d75eb93311f514f0255d9cc959b8e5a312887b46"


def _result():
    return json.loads(RESULT.read_text())


def test_execution_binds_frozen_authority_and_scale() -> None:
    result = _result()
    assert result["acquisition_authority_identity"] == AUTHORITY_ID
    assert result["price_scale_authority_identity"] == "sha256:8e0c7b7c6b929054182ff68bb9eb3b8499e072b2b2c631f2ee07a67ab9d46c80"
    assert result["planned_cell_count"] == 14400


def test_manifest_is_complete_deterministic_and_hash_bound() -> None:
    result = _result()
    rows = [json.loads(line) for line in MANIFEST.read_text().splitlines()]
    assert len(rows) == 14400
    assert [row["cell_id"] for row in rows] == sorted(row["cell_id"] for row in rows)
    assert result["inventory_counts"]["planned"] == len(rows)
    assert sum(result["inventory_counts"][key] for key in ("acquired", "unavailable", "invalid", "rejected")) == len(rows)
    assert hashlib.sha256(MANIFEST.read_bytes()).hexdigest() == result["manifest_sha256"]


def test_every_acquired_raw_object_is_present_and_hash_valid() -> None:
    rows = [json.loads(line) for line in MANIFEST.read_text().splitlines()]
    for row in rows:
        if row["status"] == "ACQUIRED":
            path = Path(row["raw_path"])
            assert path.is_file()
            assert hashlib.sha256(path.read_bytes()).hexdigest() == row["raw_sha256"]
            assert row["record_count"] > 0


def test_coverage_gate_is_mechanical_and_no_inference_was_run() -> None:
    result = _result()
    coverage = result["coverage"]
    assert result["cell_completion_rate"] == result["inventory_counts"]["acquired"] / 14400
    expected = (
        coverage["distinct_year_count"] >= 5
        and coverage["year_span"] >= 4
        and coverage["months_covered"] == list(range(1, 13))
        and coverage["weekdays_covered"] == ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]
        and coverage["utc_hours_covered"] == list(range(24))
        and result["cell_completion_rate"] >= 0.90
    )
    assert (result["coverage_gate"] == "PASSED") is expected
    assert result["spread_representativeness_assessment"] == "NOT_YET_RUN"
    assert result["economic_evaluation"] == "NOT_YET_RUN"


def test_frozen_science_remains_byte_identical() -> None:
    assert hashlib.sha256(GROSS.read_bytes()).hexdigest() == "b31f3880db7b498215880c5bc47eb68424b574ad7b1c8adfe2e88b9713cf4591"
    assert hashlib.sha256(CONCLUSION.read_bytes()).hexdigest() == "2659634806461583549482d323e9ada3f65eb5b10d4577dabd22084748a72459"
