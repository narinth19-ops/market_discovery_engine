#!/usr/bin/env python3
"""Materialize read-only M153 missingness forensics from frozen M152 evidence."""
import collections
import datetime as dt
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/external/generation3/empirical_spread/multiperiod_v1/acquisition_manifest.jsonl"
ACQUISITION = ROOT / "results/strategy_research/generation_3/152-generation-3-multiperiod-empirical-spread-acquisition-execution-v1.json"
AUTHORITY = ROOT / "docs/strategy-research/generation-3/151-generation-3-multiperiod-empirical-spread-acquisition-authority-v1.json"
OUTPUT = ROOT / "results/strategy_research/generation_3/153-generation-3-spread-acquisition-missingness-forensics-v1.json"
AUTHORITY_ID = "sha256:0ada10f38853f9cb7b3d2868d75eb93311f514f0255d9cc959b8e5a312887b46"
WEEKDAYS = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY")

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def canonical(document): return json.dumps(document, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def matrix(rows, key_name, key):
    groups = collections.defaultdict(list)
    for row in rows: groups[key(row)].append(row)
    result = []
    for label in sorted(groups, key=lambda value: str(value).zfill(8)):
        group = groups[label]; acquired = sum(row["status"] == "ACQUIRED" for row in group); planned = len(group)
        result.append({key_name: label, "planned_count": planned, "acquired_count": acquired, "non_acquired_count": planned - acquired, "completion_rate": acquired / planned})
    return result

def main():
    if OUTPUT.exists(): raise FileExistsError(f"exclusive-create boundary: {OUTPUT}")
    authority = json.loads(AUTHORITY.read_text()); acquisition = json.loads(ACQUISITION.read_text())
    assert authority["multiperiod_spread_acquisition_authority_identity"] == AUTHORITY_ID
    assert acquisition["acquisition_authority_identity"] == AUTHORITY_ID
    rows = [json.loads(line) for line in MANIFEST.read_text().splitlines()]
    assert len(rows) == 14400
    ids = [row["cell_id"] for row in rows]; assert len(ids) == len(set(ids))
    enriched = []
    for row in rows:
        stamp = dt.datetime.fromisoformat(row["cell_id"].replace("Z", "+00:00"))
        enriched.append(row | {"year": stamp.year, "month": stamp.month, "weekday": WEEKDAYS[stamp.weekday()], "utc_hour": stamp.hour})
    acquired_ids = {row["cell_id"] for row in rows if row["status"] == "ACQUIRED"}; non_ids = set(ids) - acquired_ids
    assert acquired_ids.isdisjoint(non_ids) and len(acquired_ids) == 5230 and len(non_ids) == 9170
    dispositions = collections.Counter(row["reason"] for row in rows if row["status"] != "ACQUIRED")
    recoverability_by_reason = {
        "EMPTY_SOURCE_OBJECT": "STRUCTURALLY_UNAVAILABLE",
        "TRANSPORT_ConnectionError": "RETRY_POTENTIALLY_RECOVERABLE",
        "TRANSPORT_ConnectTimeout": "RETRY_POTENTIALLY_RECOVERABLE",
        "TRANSPORT_HTTPError": "RETRY_POTENTIALLY_RECOVERABLE",
        "TRANSPORT_ReadTimeout": "RETRY_POTENTIALLY_RECOVERABLE",
    }
    recovery = collections.Counter(recoverability_by_reason[reason] for reason, count in dispositions.items() for _ in range(count))
    matrices = {
        "year": matrix(enriched, "year", lambda row: row["year"]),
        "month": matrix(enriched, "month", lambda row: row["month"]),
        "weekday": matrix(enriched, "weekday", lambda row: row["weekday"]),
        "utc_hour": matrix(enriched, "utc_hour", lambda row: row["utc_hour"]),
        "year_month": matrix(enriched, "year_month", lambda row: f'{row["year"]}-{row["month"]:02d}'),
        "year_utc_hour": matrix(enriched, "year_utc_hour", lambda row: f'{row["year"]}-{row["utc_hour"]:02d}'),
    }
    year_rows = matrices["year"]; hour_rows = matrices["utc_hour"]; weekday_rows = matrices["weekday"]
    theoretical = len(acquired_ids) + recovery["RETRY_POTENTIALLY_RECOVERABLE"]
    document = {
        "schema_version": 1,
        "feature": "GENERATION3_MULTIPERIOD_SPREAD_ACQUISITION_MISSINGNESS_FORENSICS_V1",
        "frozen_acquisition_evidence": {"authority_identity": AUTHORITY_ID, "authority_file_sha256": sha(AUTHORITY), "acquisition_result_sha256": sha(ACQUISITION), "manifest_sha256": sha(MANIFEST), "planned_cell_universe": "EXACT_14400_SORTED_MANIFEST_CELL_IDS", "acquired_cell_universe": "EXACT_MANIFEST_STATUS_ACQUIRED_CELL_IDS"},
        "planned_cells": len(rows), "acquired_cells": len(acquired_ids), "non_acquired_cells": len(non_ids),
        "planned_equals_acquired_plus_non_acquired": len(rows) == len(acquired_ids) + len(non_ids), "cell_identity_unique": len(ids) == len(set(ids)), "acquired_non_acquired_disjoint": acquired_ids.isdisjoint(non_ids),
        "disposition_counts": dict(sorted(dispositions.items())),
        "disposition_semantics": {"EMPTY_SOURCE_OBJECT": "PROVIDER_RESPONSE_CONTAINED_NO_SOURCE_BYTES_NO_MARKET_DATA_CAUSE_NOT_INFERRED", "TRANSPORT_HTTPError": "REQUEST_FAILED_WITH_HTTP_ERROR_AFTER_FIXED_RETRIES_STATUS_CODE_NOT_PRESERVED", "TRANSPORT_ConnectionError": "CONNECTION_FAILURE_AFTER_FIXED_RETRIES", "TRANSPORT_ConnectTimeout": "CONNECT_TIMEOUT_AFTER_FIXED_RETRIES", "TRANSPORT_ReadTimeout": "READ_TIMEOUT_AFTER_FIXED_RETRIES"},
        "missingness_matrices": matrices,
        "structural_missingness_diagnostics": {
            "completely_unavailable_years": [row["year"] for row in year_rows if row["acquired_count"] == 0],
            "partially_available_years": [row["year"] for row in year_rows if 0 < row["acquired_count"] < row["planned_count"]],
            "contiguous_historical_cutoff": "NOT_OBSERVED_ALL_TEN_YEARS_HAVE_ACQUIRED_CELLS",
            "systematic_zero_completion_utc_hours": [row["utc_hour"] for row in hour_rows if row["acquired_count"] == 0],
            "systematic_zero_completion_weekdays": [row["weekday"] for row in weekday_rows if row["acquired_count"] == 0],
            "dominant_non_acquisition_reason": dispositions.most_common(1)[0][0],
            "dominant_provider_or_execution_structure": "TRANSPORT_EXECUTION_FAILURES_DOMINATE_NON_ACQUISITION",
            "approximately_dispersed_claim": "NOT_ESTABLISHED",
            "mar_mcar_mnar_claim": "NOT_MADE",
            "interpretation": "TEMPORAL_MATRICES_ARE_DESCRIPTIVE_PROVIDER_AND_EXECUTION_MISSINGNESS_DIAGNOSTICS_ONLY"
        },
        "recoverability_rule": recoverability_by_reason,
        "recoverability_counts": {key: recovery[key] for key in ("RETRY_POTENTIALLY_RECOVERABLE", "STRUCTURALLY_UNAVAILABLE", "RECOVERABILITY_UNKNOWN")},
        "theoretical_maximum_acquired_cells": theoretical,
        "theoretical_maximum_completion_rate": theoretical / len(rows),
        "current_authority_90_percent_gate_attainable": "YES" if theoretical / len(rows) >= .90 else "NO",
        "retry_authorized_by_this_artifact": False,
        "scientific_claim_boundary": {"coverage_gate": "INSUFFICIENT", "representativeness": "NOT_ASSESSED", "spread_cost_estimate_authorized": False, "economic_evaluation_authorized": False, "acquired_empirical_observations_preserved_as_evidence": True},
        "spread_magnitudes_inspected": False, "network_access_performed": False, "frozen_evidence_modified": False,
        "terminal_disposition": "SPREAD_ACQUISITION_MISSINGNESS_FORENSICS_FROZEN_COVERAGE_INSUFFICIENT_RETRY_NOT_AUTHORIZED"
    }
    document["spread_acquisition_missingness_forensics_identity"] = "sha256:" + hashlib.sha256(canonical(document)).hexdigest()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("x") as handle: json.dump(document, handle, indent=2, sort_keys=True); handle.write("\n")
    print(document["spread_acquisition_missingness_forensics_identity"])

if __name__ == "__main__": main()
