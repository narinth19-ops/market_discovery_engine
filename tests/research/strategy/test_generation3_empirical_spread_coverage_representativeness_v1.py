import hashlib
import json
import lzma
from pathlib import Path
import struct


CONTRACT = Path(
    "docs/strategy-research/generation-3/"
    "149-generation-3-empirical-spread-coverage-representativeness-v1-contract.json"
)
SOURCE = Path(
    "data/external/generation3/empirical_spread/"
    "dukascopy_xauusd_2025-01-02_12h_ticks.bi5"
)
RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result_corrective_v1.json"
)
CONCLUSION = Path(
    "results/strategy_research/generation_3/"
    "gross_property_conclusion_corrective_v1.json"
)
M148 = "sha256:287764193283388f0ec4366ca872d205e54fc0e751e1da76077589917278f243"
SOURCE_SHA = "328cad4ec32717444971725998d0ca8a55c8261524e50426bf18f13676e6ce6e"
RESULT_SHA = "b31f3880db7b498215880c5bc47eb68424b574ad7b1c8adfe2e88b9713cf4591"
CONCLUSION_SHA = "2659634806461583549482d323e9ada3f65eb5b10d4577dabd22084748a72459"


def _load():
    return json.loads(CONTRACT.read_text())


def _rows():
    payload = lzma.decompress(SOURCE.read_bytes())
    return [
        struct.unpack(">IIIff", payload[offset:offset + 20])
        for offset in range(0, len(payload), 20)
    ]


def _percentile(values, probability):
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


def test_contract_has_valid_canonical_identity() -> None:
    document = _load()
    identity = document.pop("spread_coverage_contract_identity")
    encoded = json.dumps(
        document,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    assert identity == "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_contract_binds_source_and_preserves_raw_bytes() -> None:
    document = _load()
    assert document["source_empirical_spread_identity"] == M148
    assert document["source_raw_sha256"] == SOURCE_SHA
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == SOURCE_SHA
    assert document["raw_source_transformed"] is False


def test_status_domain_is_explicit_and_current_hour_is_diagnostic_only() -> None:
    document = _load()
    assert document["coverage_status_domain"] == [
        "DIAGNOSTIC_ONLY",
        "PARTIAL_EMPIRICAL",
        "SUFFICIENT_FOR_EVALUATION",
    ]
    assert document["spread_coverage_status"] == "DIAGNOSTIC_ONLY"
    assert document["representative_for_2016_2025"] is False


def test_minimum_coverage_axes_are_frozen() -> None:
    minimum = _load()["minimum_sufficient_coverage"]
    assert minimum["years"] == list(range(2016, 2026))
    assert minimum["months"] == list(range(1, 13))
    assert minimum["seasons"] == ["Q1", "Q2", "Q3", "Q4"]
    assert minimum["sessions"] == [
        "ASIA",
        "LONDON",
        "NEW_YORK",
        "ROLLOVER_WINDOW",
    ]
    assert minimum["weekdays"] == [
        "MONDAY",
        "TUESDAY",
        "WEDNESDAY",
        "THURSDAY",
        "FRIDAY",
    ]
    assert minimum["spread_conditions"] == ["NORMAL", "STRESSED"]
    assert minimum["frozen_trade_quote_mapping_coverage"] == "100_PERCENT"


def test_normal_and_stressed_labels_must_be_ex_ante() -> None:
    conditions = _load()["condition_stratification"]
    assert conditions[
        "labels_must_precede_expanded_source_distribution_inspection"
    ] is True
    assert conditions["stress_may_be_defined_from_profitability"] is False
    assert conditions["stress_may_be_selected_from_high_observed_spreads"] is False
    assert conditions["required_basis"] == (
        "EXOGENOUS_CALENDAR_OR_PREREGISTERED_MARKET_STATE"
    )


def test_current_coverage_gaps_are_explicit() -> None:
    observed = _load()["observed_coverage"]
    assert observed["years"] == [2025]
    assert observed["months"] == [1]
    assert observed["seasons"] == ["Q1"]
    assert observed["weekdays"] == ["THURSDAY"]
    assert observed["utc_hours"] == [12]
    assert observed["distinct_days"] == 1
    assert observed["normal_stressed_classification"] == "NOT_AVAILABLE"


def test_distribution_matches_raw_bid_ask_ticks() -> None:
    rows = _rows()
    spreads = [ask - bid for _, ask, bid, _, _ in rows]
    distribution = _load()["observed_spread_distribution"]
    ordered = sorted(spreads)
    median = ordered[len(ordered) // 2]
    mean = sum(spreads) / len(spreads)
    assert distribution["unit"] == "RAW_PROVIDER_PRICE_INTEGER_UNIT"
    assert distribution["quote_count"] == len(rows) == 12043
    assert distribution["median"] == median == 491
    assert distribution["mean"] == mean
    assert distribution["p90"] == _percentile(spreads, 0.90) == 590
    assert distribution["p95"] == _percentile(spreads, 0.95) == 614
    assert distribution["p99"] == _percentile(spreads, 0.99) == 657
    assert distribution["minimum"] == min(spreads) == 1
    assert distribution["maximum"] == max(spreads) == 761


def test_zero_invalid_and_time_weighted_statistics_match_source() -> None:
    rows = _rows()
    spreads = [ask - bid for _, ask, bid, _, _ in rows]
    weights = [rows[i + 1][0] - rows[i][0] for i in range(len(rows) - 1)]
    time_weighted = sum(
        spreads[i] * weights[i] for i in range(len(weights))
    ) / sum(weights)
    distribution = _load()["observed_spread_distribution"]
    assert distribution["zero_spread_proportion"] == 0.0
    assert distribution["invalid_spread_proportion"] == 0.0
    assert distribution["zero_or_invalid_spread_proportion"] == 0.0
    assert distribution["time_weighted_mean"] == time_weighted
    assert distribution["time_weighted_duration_ms"] == 3599657


def test_no_extrapolation_or_economic_evaluation_is_authorized() -> None:
    document = _load()
    assert document["interpolation_authorized"] is False
    assert document["extrapolation_to_2016_2025_authorized"] is False
    assert document["economic_evaluation_authorized"] is False
    assert document["economic_evaluation_performed"] is False


def test_frozen_gross_artifacts_remain_unchanged() -> None:
    assert hashlib.sha256(RESULT.read_bytes()).hexdigest() == RESULT_SHA
    assert hashlib.sha256(CONCLUSION.read_bytes()).hexdigest() == CONCLUSION_SHA
