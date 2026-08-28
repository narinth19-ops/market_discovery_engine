import hashlib
import json
import lzma
from pathlib import Path
import struct


AUTHORITY = Path(
    "docs/strategy-research/generation-3/"
    "150-generation-3-empirical-spread-unit-semantics-price-scale-authority-v1.json"
)
SOURCE = Path(
    "data/external/generation3/empirical_spread/"
    "dukascopy_xauusd_2025-01-02_12h_ticks.bi5"
)
METADATA = Path(
    "data/external/generation3/empirical_spread/metadata/"
    "dukascopy_japan_commodity_cfd_guidebook_202408.pdf"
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
M149 = "sha256:a7e4379e6e9a620ded6d03725dd178270f369276e98137369a48995e19400d88"
SOURCE_SHA = "328cad4ec32717444971725998d0ca8a55c8261524e50426bf18f13676e6ce6e"
METADATA_SHA = "450a74849852be51bf0971887e22ad8d25351b27b409792a2fcea5f029bf3084"
RESULT_SHA = "b31f3880db7b498215880c5bc47eb68424b574ad7b1c8adfe2e88b9713cf4591"
CONCLUSION_SHA = "2659634806461583549482d323e9ada3f65eb5b10d4577dabd22084748a72459"


def _load():
    return json.loads(AUTHORITY.read_text())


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


def _summary(values, rows):
    weights = [rows[i + 1][0] - rows[i][0] for i in range(len(rows) - 1)]
    return {
        "median": _percentile(values, 0.50),
        "mean": sum(values) / len(values),
        "p90": _percentile(values, 0.90),
        "p95": _percentile(values, 0.95),
        "p99": _percentile(values, 0.99),
        "minimum": min(values),
        "maximum": max(values),
        "time_weighted_mean": sum(
            values[i] * weights[i] for i in range(len(weights))
        ) / sum(weights),
    }


def test_authority_has_valid_canonical_identity() -> None:
    document = _load()
    identity = document.pop("price_scale_authority_identity")
    encoded = json.dumps(
        document,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    assert identity == "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_authority_binds_exact_spread_source_and_coverage_contract() -> None:
    document = _load()
    assert document["source_empirical_spread_identity"] == M148
    assert document["source_spread_coverage_contract_identity"] == M149
    assert document["source_raw_sha256"] == SOURCE_SHA


def test_provider_metadata_is_frozen_and_authoritative() -> None:
    evidence = _load()["provider_scale_evidence"]
    assert METADATA.is_file()
    assert hashlib.sha256(METADATA.read_bytes()).hexdigest() == METADATA_SHA
    assert evidence["metadata_sha256"] == METADATA_SHA
    assert evidence["instrument"] == "XAU/USD"
    assert evidence["minimum_quote_increment_price"] == "0.001"
    assert evidence["minimum_quote_increment_pip"] == "0.1"


def test_raw_integer_price_mapping_and_pip_semantics_are_resolved() -> None:
    semantics = _load()["unit_semantics"]
    assert semantics["raw_encoding"] == "UINT32_INTEGER_PRICE"
    assert semantics["raw_to_price_divisor"] == 1000
    assert semantics["one_raw_integer_unit_price"] == "0.001"
    assert semantics["one_raw_integer_unit_pips"] == "0.1"
    assert semantics["one_pip_price"] == "0.01"
    assert semantics["raw_quotes_already_normalized"] is False


def test_first_quote_conversion_and_bid_ask_spread_are_exact() -> None:
    first = _rows()[0]
    _, ask_integer, bid_integer, _, _ = first
    assert ask_integer == 2642302
    assert bid_integer == 2641704
    assert ask_integer >= bid_integer
    assert ask_integer / 1000 == 2642.302
    assert bid_integer / 1000 == 2641.704
    assert (ask_integer - bid_integer) / 1000 == 0.598


def test_all_quotes_preserve_bid_ask_order_and_spread_formula() -> None:
    rows = _rows()
    assert all(ask >= bid for _, ask, bid, _, _ in rows)
    formula = _load()["conversion_formulas"]
    assert formula["absolute_price_spread"] == "(ask_integer-bid_integer)/1000"
    assert formula["contemporaneous_mid_price"] == "(ask_integer+bid_integer)/(2*1000)"
    assert formula["relative_spread_return"] == (
        "2*(ask_integer-bid_integer)/(ask_integer+bid_integer)"
    )
    assert formula["spread_bps"] == "relative_spread_return*10000"


def test_all_four_diagnostic_distributions_match_raw_source() -> None:
    rows = _rows()
    raw = [ask - bid for _, ask, bid, _, _ in rows]
    absolute = [value / 1000 for value in raw]
    relative = [
        2 * (ask - bid) / (ask + bid)
        for _, ask, bid, _, _ in rows
    ]
    bps = [value * 10000 for value in relative]
    observed = _load()["diagnostic_distributions"]
    for name, values in (
        ("raw_provider_integer_units", raw),
        ("absolute_xauusd_price", absolute),
        ("relative_spread_return", relative),
        ("spread_bps", bps),
    ):
        expected = _summary(values, rows)
        for key, value in expected.items():
            assert observed[name][key] == value


def test_coverage_and_gross_science_remain_immutable() -> None:
    document = _load()
    assert document["spread_coverage_status"] == "DIAGNOSTIC_ONLY"
    assert document["representative_for_2016_2025"] is False
    assert document["extrapolation_authorized"] is False
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == SOURCE_SHA
    assert hashlib.sha256(RESULT.read_bytes()).hexdigest() == RESULT_SHA
    assert hashlib.sha256(CONCLUSION.read_bytes()).hexdigest() == CONCLUSION_SHA


def test_economic_evaluation_remains_closed() -> None:
    document = _load()
    assert document["spread_unit_semantics"] == "RESOLVED"
    assert document["economic_evaluation_authorized"] is False
    assert document["economic_evaluation_performed"] is False
    assert document["converted_values_are_economic_costs"] is False
