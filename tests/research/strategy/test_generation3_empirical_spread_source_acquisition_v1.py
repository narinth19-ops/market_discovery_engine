import hashlib
import json
import lzma
from pathlib import Path
import struct


AUTHORITY = Path(
    "docs/strategy-research/generation-3/"
    "148-generation-3-empirical-spread-source-acquisition-v1.json"
)
SOURCE = Path(
    "data/external/generation3/empirical_spread/"
    "dukascopy_xauusd_2025-01-02_12h_ticks.bi5"
)
SOURCE_SHA = "328cad4ec32717444971725998d0ca8a55c8261524e50426bf18f13676e6ce6e"
M146 = "sha256:52f9d25e24f62016bbdb6f5b6e079e699e0b5322ca58bf4446da33e8c0cd0d38"
M147 = "sha256:952ae2965e266d432c71414eb7b36e790e42b9d4325c48dd6f1bf826b32c3099"


def _load():
    return json.loads(AUTHORITY.read_text())


def test_authority_has_valid_canonical_identity() -> None:
    document = _load()
    identity = document.pop("empirical_spread_source_identity")
    encoded = json.dumps(
        document,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    assert identity == "sha256:" + hashlib.sha256(encoded).hexdigest()


def test_authority_binds_exact_predecessors() -> None:
    document = _load()
    assert document["source_economic_feasibility_v1_contract_identity"] == M146
    assert document["source_empirical_cost_source_authority_identity"] == M147


def test_raw_source_file_has_frozen_identity() -> None:
    document = _load()
    assert SOURCE.is_file()
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == SOURCE_SHA
    assert document["source_file"]["path"] == str(SOURCE)
    assert document["source_file"]["sha256"] == SOURCE_SHA
    assert document["source_file"]["byte_size"] == 46640


def test_provider_venue_and_account_context_are_explicit() -> None:
    context = _load()["execution_context"]
    assert context["provider"] == "DUKASCOPY_BANK_SA"
    assert context["venue"] == "SWFX_SWISS_FOREX_MARKETPLACE"
    assert context["account_context"] == (
        "PUBLIC_HISTORICAL_FEED_NOT_ACCOUNT_SPECIFIC"
    )
    assert context["environment"] == "LIVE_HISTORICAL_DATA"


def test_source_is_xauusd_bid_ask_tick_data_not_ohlc() -> None:
    source = _load()["source_semantics"]
    assert source["instrument"] == "XAUUSD"
    assert source["data_type"] == "BID_ASK_TICK"
    assert source["fields"] == [
        "milliseconds_from_hour_start",
        "ask_integer",
        "bid_integer",
        "ask_volume",
        "bid_volume",
    ]
    assert source["spread_inferred_from_ohlc"] is False


def test_timestamps_timezone_coverage_and_sampling_are_exact() -> None:
    source = _load()["source_semantics"]
    assert source["timezone"] == "UTC"
    assert source["timestamps_transformed"] is False
    assert source["coverage_start"] == "2025-01-02T12:00:00.060000Z"
    assert source["coverage_end"] == "2025-01-02T12:59:59.717000Z"
    assert source["sampling_frequency"] == "EVENT_DRIVEN_TICK_BY_TICK_IRREGULAR"


def test_raw_tick_payload_is_structurally_valid() -> None:
    payload = lzma.decompress(SOURCE.read_bytes())
    assert len(payload) == 240860
    assert len(payload) % 20 == 0
    rows = [
        struct.unpack(">IIIff", payload[offset:offset + 20])
        for offset in range(0, len(payload), 20)
    ]
    assert len(rows) == 12043
    assert rows[0][0] == 60
    assert rows[-1][0] == 3599717
    assert all(left[0] <= right[0] for left, right in zip(rows, rows[1:]))
    assert all(ask >= bid for _, ask, bid, _, _ in rows)


def test_source_provenance_is_primary_and_explicit() -> None:
    provenance = _load()["source_provenance"]
    assert provenance["acquisition_url"] == (
        "https://datafeed.dukascopy.com/datafeed/"
        "XAUUSD/2025/00/02/12h_ticks.bi5"
    )
    assert provenance["provider_historical_export_url"].startswith(
        "https://www.dukascopy.com/"
    )
    assert provenance["acquisition_method"] == "HTTPS_DIRECT_RAW_PROVIDER_FILE"


def test_source_selection_is_result_independent() -> None:
    independence = _load()["result_independence"]
    assert independence["generation3_profitability_inspected_for_selection"] is False
    assert independence["break_even_expectancy_used"] is False
    assert independence["stress_0_00025_used_as_empirical_spread"] is False
    assert independence["source_tuned_or_compared_for_profitability"] is False


def test_limited_source_does_not_authorize_economic_evaluation() -> None:
    document = _load()
    assert document["spread_source_status"] == "AVAILABLE"
    assert document["coverage_sufficient_for_final_economic_evaluation"] is False
    assert document["empirical_spread_result_materialized"] is False
    assert document["economic_evaluation_authorized"] is False
    assert document["economic_evaluation_performed"] is False
