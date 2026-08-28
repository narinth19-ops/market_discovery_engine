#!/usr/bin/env python3
"""Execute frozen M151 quote acquisition without computing spread statistics."""
import argparse, calendar, concurrent.futures, datetime as dt, hashlib, json, lzma
from pathlib import Path
import struct, threading, time
import requests

ROOT = Path(__file__).resolve().parents[1]
AUTHORITY_PATH = ROOT / "docs/strategy-research/generation-3/151-generation-3-multiperiod-empirical-spread-acquisition-authority-v1.json"
DATA_ROOT = ROOT / "data/external/generation3/empirical_spread/multiperiod_v1"
MANIFEST_PATH = DATA_ROOT / "acquisition_manifest.jsonl"
RESULT_PATH = ROOT / "results/strategy_research/generation_3/152-generation-3-multiperiod-empirical-spread-acquisition-execution-v1.json"
AUTHORITY_ID = "sha256:0ada10f38853f9cb7b3d2868d75eb93311f514f0255d9cc959b8e5a312887b46"
SCALE_ID = "sha256:8e0c7b7c6b929054182ff68bb9eb3b8499e072b2b2c631f2ee07a67ab9d46c80"
THREAD_LOCAL = threading.local()

def canonical_hash(document):
    return "sha256:" + hashlib.sha256(json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def planned_cells():
    cells = []
    for year in range(2016, 2026):
        for month in range(1, 13):
            weeks = calendar.monthcalendar(year, month)
            for weekday in range(5):
                day = next(week[weekday] for week in weeks if week[weekday])
                for hour in range(24):
                    stamp = dt.datetime(year, month, day, hour, tzinfo=dt.timezone.utc)
                    cell_id = stamp.strftime("%Y-%m-%dT%H:00:00Z")
                    url = f"https://datafeed.dukascopy.com/datafeed/XAUUSD/{year}/{month - 1:02d}/{day:02d}/{hour:02d}h_ticks.bi5"
                    raw_path = DATA_ROOT / "raw" / f"{year}" / f"{month:02d}" / f"{day:02d}" / f"{hour:02d}h_ticks.bi5"
                    cells.append((cell_id, url, raw_path))
    return cells

def validate(payload):
    try: decoded = lzma.decompress(payload)
    except lzma.LZMAError as exc: return False, 0, f"LZMA_ERROR:{type(exc).__name__}"
    if not decoded or len(decoded) % 20: return False, 0, "EMPTY_OR_NON_20_BYTE_RECORD_PAYLOAD"
    previous = -1
    for count, offset in enumerate(range(0, len(decoded), 20), 1):
        millis, ask, bid, _, _ = struct.unpack(">IIIff", decoded[offset:offset + 20])
        if millis < previous or millis >= 3_600_000: return False, count - 1, "TIMESTAMP_OUT_OF_ORDER_OR_OUTSIDE_HOUR"
        if ask < bid: return False, count - 1, "ASK_BELOW_BID"
        previous = millis
    return True, count, None

def row(cell_id, url, status, **fields):
    return {"cell_id": cell_id, "source_url": url, "status": status, **fields}

def acquire(cell, retries):
    cell_id, url, raw_path = cell
    if raw_path.exists():
        payload = raw_path.read_bytes(); valid, count, reason = validate(payload)
        if valid: return row(cell_id, url, "ACQUIRED", raw_path=str(raw_path.relative_to(ROOT)), raw_sha256=hashlib.sha256(payload).hexdigest(), byte_count=len(payload), record_count=count, response_headers_identity="RESUMED_FROM_PRESERVED_RAW_BYTES", reason=None)
    last_reason = None
    if not hasattr(THREAD_LOCAL, "session"):
        THREAD_LOCAL.session = requests.Session()
    for attempt in range(retries + 1):
        try:
            response = THREAD_LOCAL.session.get(url, timeout=45, headers={"User-Agent": "MarketDiscoveryEngine-M151/1.0", "Accept": "application/octet-stream"})
            if response.status_code == 404: return row(cell_id, url, "UNAVAILABLE", raw_path=None, raw_sha256=None, byte_count=0, record_count=0, response_headers_identity=None, reason="HTTP_404")
            if response.status_code >= 400:
                last_reason = f"HTTP_{response.status_code}"
                raise requests.HTTPError(last_reason)
            payload = response.content
            headers = {k.lower(): v for k, v in response.headers.items() if k.lower() in {"content-length", "last-modified", "etag", "content-type"}}
            if not payload: return row(cell_id, url, "UNAVAILABLE", raw_path=None, raw_sha256=None, byte_count=0, record_count=0, response_headers_identity=canonical_hash(headers), reason="EMPTY_SOURCE_OBJECT")
            valid, count, reason = validate(payload)
            if not valid: return row(cell_id, url, "INVALID", raw_path=None, raw_sha256=hashlib.sha256(payload).hexdigest(), byte_count=len(payload), record_count=count, response_headers_identity=canonical_hash(headers), reason=reason)
            raw_path.parent.mkdir(parents=True, exist_ok=True); raw_path.write_bytes(payload)
            return row(cell_id, url, "ACQUIRED", raw_path=str(raw_path.relative_to(ROOT)), raw_sha256=hashlib.sha256(payload).hexdigest(), byte_count=len(payload), record_count=count, response_headers_identity=canonical_hash(headers), reason=None)
        except Exception as exc: last_reason = f"TRANSPORT_{type(exc).__name__}"
        if attempt < retries: time.sleep(1 + attempt)
    return row(cell_id, url, "REJECTED", raw_path=None, raw_sha256=None, byte_count=0, record_count=0, response_headers_identity=None, reason=last_reason)

def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--workers", type=int, default=48); parser.add_argument("--retries", type=int, default=3); args = parser.parse_args()
    authority = json.loads(AUTHORITY_PATH.read_text())
    assert authority["multiperiod_spread_acquisition_authority_identity"] == AUTHORITY_ID
    assert authority["source_price_scale_authority_identity"] == SCALE_ID
    cells = planned_cells(); assert len(cells) == 14400; DATA_ROOT.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool: rows = list(pool.map(lambda cell: acquire(cell, args.retries), cells))
    rows.sort(key=lambda value: value["cell_id"])
    manifest = "".join(json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n" for value in rows); MANIFEST_PATH.write_text(manifest)
    counts = {key: 0 for key in ("acquired", "unavailable", "invalid", "duplicate", "rejected")}
    for value in rows: counts[value["status"].lower()] += 1
    stamps = [dt.datetime.fromisoformat(value["cell_id"].replace("Z", "+00:00")) for value in rows if value["status"] == "ACQUIRED"]
    years = sorted({stamp.year for stamp in stamps}); months = sorted({stamp.month for stamp in stamps}); hours = sorted({stamp.hour for stamp in stamps})
    weekdays = [name for index, name in enumerate(("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY")) if any(stamp.weekday() == index for stamp in stamps)]
    completion = counts["acquired"] / len(rows); year_span = max(years) - min(years) if years else 0
    passed = len(years) >= 5 and year_span >= 4 and months == list(range(1, 13)) and len(weekdays) == 5 and hours == list(range(24)) and completion >= .90
    result = {"schema_version": 1, "feature": "GENERATION3_MULTIPERIOD_EMPIRICAL_SPREAD_ACQUISITION_EXECUTION_V1", "acquisition_authority_identity": AUTHORITY_ID, "price_scale_authority_identity": SCALE_ID, "planned_cell_count": len(rows), "inventory_counts": {"planned": len(rows), **counts}, "cell_completion_rate": completion, "manifest_path": str(MANIFEST_PATH.relative_to(ROOT)), "manifest_sha256": hashlib.sha256(manifest.encode()).hexdigest(), "coverage": {"distinct_years": years, "distinct_year_count": len(years), "year_span": year_span, "months_covered": months, "weekdays_covered": weekdays, "utc_hours_covered": hours}, "coverage_gate": "PASSED" if passed else "INSUFFICIENT", "multiperiod_spread_acquisition": "COMPLETED" if counts["acquired"] == len(rows) else ("PARTIALLY_COMPLETED" if counts["acquired"] else "FAILED"), "spread_representativeness_assessment": "NOT_YET_RUN", "economic_evaluation": "NOT_YET_RUN", "spread_distribution_computed": False, "validation_mode": "FAIL_CLOSED"}
    RESULT_PATH.parent.mkdir(parents=True, exist_ok=True); RESULT_PATH.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("multiperiod_spread_acquisition", "planned_cell_count", "inventory_counts", "cell_completion_rate", "coverage_gate")}))

if __name__ == "__main__": main()
