import hashlib
import json
from pathlib import Path


AUTHORITY = Path(
    "docs/strategy-research/generation-3/"
    "151-generation-3-multiperiod-empirical-spread-acquisition-authority-v1.json"
)
RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result_corrective_v1.json"
)
CONCLUSION = Path(
    "results/strategy_research/generation_3/"
    "gross_property_conclusion_corrective_v1.json"
)
M146 = "sha256:52f9d25e24f62016bbdb6f5b6e079e699e0b5322ca58bf4446da33e8c0cd0d38"
M148 = "sha256:287764193283388f0ec4366ca872d205e54fc0e751e1da76077589917278f243"
M149 = "sha256:a7e4379e6e9a620ded6d03725dd178270f369276e98137369a48995e19400d88"
M150 = "sha256:8e0c7b7c6b929054182ff68bb9eb3b8499e072b2b2c631f2ee07a67ab9d46c80"
RESULT_SHA = "b31f3880db7b498215880c5bc47eb68424b574ad7b1c8adfe2e88b9713cf4591"
CONCLUSION_SHA = "2659634806461583549482d323e9ada3f65eb5b10d4577dabd22084748a72459"


def _load():
    return json.loads(AUTHORITY.read_text())


def test_authority_has_valid_canonical_identity() -> None:
    document = _load()
    identity = document.pop("multiperiod_spread_acquisition_authority_identity")
    encoded = json.dumps(
        document, ensure_ascii=False, allow_nan=False, sort_keys=True,
        separators=(",", ":"),
    ).encode()
    assert identity == "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_authority_binds_all_frozen_scientific_sources() -> None:
    document = _load()
    assert document["source_economic_feasibility_contract_identity"] == M146
    assert document["source_empirical_spread_identity"] == M148
    assert document["source_spread_coverage_contract_identity"] == M149
    assert document["source_price_scale_authority_identity"] == M150


def test_source_availability_is_partial_and_acquisition_is_not_performed() -> None:
    document = _load()
    assert document["historical_spread_source_status"] == "SOURCE_PARTIALLY_AVAILABLE"
    assert document["availability_adjudication"]["payload_downloaded"] is False
    assert document["actual_acquisition_performed"] is False
    assert document["acquired_output_created"] is False


def test_sampling_is_deterministic_and_value_blind() -> None:
    rule = _load()["deterministic_sampling_rule"]
    assert rule["date_rule"] == "FIRST_OCCURRENCE_OF_EACH_UTC_WEEKDAY_IN_EACH_REQUESTED_YEAR_MONTH"
    assert rule["utc_hours"] == list(range(24))
    assert rule["spread_values_may_influence_selection"] is False
    assert rule["missing_file_replacement"] == "NONE_RECORD_MISSING"
    assert rule["existing_one_hour_sample_may_substitute"] is False


def test_contract_covers_required_temporal_axes_and_tail_diagnostics() -> None:
    document = _load()
    axes = document["required_stratification_axes"]
    assert axes["months"] == list(range(1, 13))
    assert axes["weekdays"] == ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]
    assert axes["utc_hours"] == list(range(24))
    assert set(axes["derived_sessions"]) == {"ASIA", "LONDON", "NEW_YORK", "OTHER"}
    tail = document["ordinary_and_wide_spread_method"]
    assert tail["wide_threshold"] == "POOLED_EMPIRICAL_SPREAD_BPS_P95"
    assert tail["classification_may_select_source_periods"] is False


def test_missing_duplicates_ordering_and_raw_provenance_fail_closed() -> None:
    document = _load()
    handling = document["record_handling"]
    assert handling["interpolation"] == "PROHIBITED"
    assert handling["manufactured_quotes"] == "PROHIBITED"
    assert handling["out_of_order_ticks"] == "FAIL_FILE_VALIDATION"
    assert handling["same_timestamp_ticks"] == "PRESERVE_SOURCE_ORDER_ZERO_DURATION_EXCEPT_LAST"
    provenance = document["provenance_and_hashing"]
    assert provenance["raw_bytes_preserved"] is True
    assert provenance["raw_file_sha256_required"] is True


def test_minimum_coverage_and_inference_scope_are_explicit() -> None:
    document = _load()
    minimum = document["minimum_coverage_requirement"]
    assert minimum["distinct_calendar_years"] == 5
    assert minimum["minimum_year_span"] == 4
    assert minimum["all_months_required"] is True
    assert minimum["all_weekdays_required"] is True
    assert minimum["all_utc_hours_required"] is True
    assert minimum["planned_cell_completion_fraction"] == "AT_LEAST_0.90"
    assert document["inference_scope"]["automatic_transport_to_2016_2025"] is False


def test_state_domain_and_representativeness_remain_closed() -> None:
    document = _load()
    assert document["status_domain"] == [
        "SOURCE_AVAILABLE", "SOURCE_PARTIALLY_AVAILABLE", "SOURCE_UNAVAILABLE",
        "COVERAGE_INSUFFICIENT", "REPRESENTATIVENESS_NOT_ESTABLISHED",
        "REPRESENTATIVENESS_ESTABLISHED",
    ]
    assert document["representativeness_for_economic_inference"] == "NOT_YET_ESTABLISHED"
    assert document["economic_evaluation_authorized"] is False
    assert document["economic_evaluation_performed"] is False


def test_gross_science_is_byte_identical() -> None:
    assert hashlib.sha256(RESULT.read_bytes()).hexdigest() == RESULT_SHA
    assert hashlib.sha256(CONCLUSION.read_bytes()).hexdigest() == CONCLUSION_SHA
