"""M145 Generation-3 frozen production historical input loader.

This boundary verifies the exact M144 production input authority before parsing
any production data.

It does not:
- evaluate historical outcomes;
- construct trades;
- publish the historical result;
- consume M145 authorization;
- mutate scientific parameters;
- authorize monthly 2026 raw files.
"""

from __future__ import annotations

from datetime import datetime
import hashlib
import json
from pathlib import Path
from typing import Mapping

import pandas as pd


GENERATION3_PRODUCTION_RUNTIME_INGRESS_INPUT_IDENTITY_FREEZE_IDENTITY = (
    "sha256:"
    "fb4228fc019bdd93595ac397803028fa4d453db1736c94cad541610348cd0ba0"
)

GENERATION3_EXACT_INPUT_IDENTITY_BINDING_REQUIRED = True
GENERATION3_INPUT_MUTATION_ALLOWED = False

GENERATION3_OBSERVATION_CALIBRATION_YEAR = 2015
GENERATION3_OBSERVATION_RUNTIME_YEARS = tuple(range(2016, 2026))
GENERATION3_RAW_BAR_RUNTIME_YEARS = tuple(range(2016, 2027))

GENERATION3_2026_RAW_BAR_ROLE = (
    "LATE_2025_T_PLUS_ONE_AND_EXIT_CONTINUATION_ONLY"
)
GENERATION3_2026_MONTHLY_RAW_FILES_AUTHORIZED = False

GENERATION3_RUNTIME_INVOCATION_AUTHORIZED = False
GENERATION3_RESULT_MATERIALIZATION_AUTHORIZED = False
GENERATION3_M145_AUTHORIZATION_CONSUMPTION_ALLOWED = False


_M144 = Path(
    "docs/strategy-research/generation-3/"
    "144-generation-3-production-runtime-ingress-input-identity-freeze.json"
)

_RESULT = Path(
    "results/strategy_research/generation_3/"
    "historical_evaluation_result.json"
)


def _canonical_identity(document: Mapping[str, object]) -> str:
    material = dict(document)
    material.pop(
        "production_runtime_ingress_input_identity_freeze_identity",
        None,
    )
    encoded = json.dumps(
        material,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def _load_m144() -> dict[str, object]:
    if not _M144.is_file():
        raise RuntimeError("Generation-3 M144 authority artifact is missing")

    document = json.loads(_M144.read_text())

    observed = document.get(
        "production_runtime_ingress_input_identity_freeze_identity"
    )
    if (
        observed
        != GENERATION3_PRODUCTION_RUNTIME_INGRESS_INPUT_IDENTITY_FREEZE_IDENTITY
    ):
        raise RuntimeError("Generation-3 M144 authority identity mismatch")

    if _canonical_identity(document) != observed:
        raise RuntimeError(
            "Generation-3 M144 authority canonical identity mismatch"
        )

    return document


def _verify_partition(
    partition: Mapping[str, object],
    *,
    expected_year: int,
    expected_role: str,
) -> Path:
    if partition.get("year") != expected_year:
        raise RuntimeError(
            f"Generation-3 frozen partition year mismatch: {expected_year}"
        )

    if partition.get("role") != expected_role:
        raise RuntimeError(
            f"Generation-3 frozen partition role mismatch: {expected_year}"
        )

    raw_path = partition.get("path")
    expected_identity = partition.get("sha256")

    if not isinstance(raw_path, str):
        raise RuntimeError("Generation-3 frozen partition path is invalid")

    if not isinstance(expected_identity, str):
        raise RuntimeError(
            "Generation-3 frozen partition identity is invalid"
        )

    path = Path(raw_path)

    if not path.is_file():
        raise RuntimeError(
            f"Generation-3 frozen production input is missing: {path}"
        )

    observed_identity = _sha256(path)

    if observed_identity != expected_identity:
        raise RuntimeError(
            f"Generation-3 frozen production input identity mismatch: {path}"
        )

    return path


def _observation_partitions(
    document: Mapping[str, object],
) -> tuple[Mapping[str, object], ...]:
    value = document.get("observation_partitions")
    if not isinstance(value, list):
        raise RuntimeError(
            "Generation-3 M144 observation partition inventory mismatch"
        )

    partitions = tuple(value)

    if len(partitions) != 11:
        raise RuntimeError(
            "Generation-3 M144 observation partition count mismatch"
        )

    if not all(isinstance(item, Mapping) for item in partitions):
        raise RuntimeError(
            "Generation-3 M144 observation partition schema mismatch"
        )

    return partitions


def _raw_bar_partitions(
    document: Mapping[str, object],
) -> tuple[Mapping[str, object], ...]:
    value = document.get("raw_bar_partitions")
    if not isinstance(value, list):
        raise RuntimeError(
            "Generation-3 M144 raw-bar partition inventory mismatch"
        )

    partitions = tuple(value)

    if len(partitions) != 11:
        raise RuntimeError(
            "Generation-3 M144 raw-bar partition count mismatch"
        )

    if not all(isinstance(item, Mapping) for item in partitions):
        raise RuntimeError(
            "Generation-3 M144 raw-bar partition schema mismatch"
        )

    return partitions


def load_generation3_m145_production_observation_rows(
) -> tuple[dict[str, object], ...]:
    """Load exact frozen 2016-2025 condition-row source observations.

    M144's 2015 observation partition is verified as calibration prior state,
    but is deliberately not returned as a historical runtime event source.
    """
    document = _load_m144()
    partitions = _observation_partitions(document)

    by_year = {
        int(item["year"]): item
        for item in partitions
    }

    if set(by_year) != set(range(2015, 2026)):
        raise RuntimeError(
            "Generation-3 frozen observation year inventory mismatch"
        )

    # Verify calibration authority even though it is not emitted.
    _verify_partition(
        by_year[2015],
        expected_year=2015,
        expected_role="CALIBRATION_PRIOR_STATE_ONLY",
    )

    rows: list[dict[str, object]] = []

    for year in GENERATION3_OBSERVATION_RUNTIME_YEARS:
        path = _verify_partition(
            by_year[year],
            expected_year=year,
            expected_role="PREDICATE_TIMESTAMP_CONDITION_BAR_ATR14",
        )

        frame = pd.read_parquet(path)

        required = {"timestamp", "atr"}
        missing = required - set(frame.columns)
        if missing:
            raise RuntimeError(
                "Generation-3 observation input missing required columns: "
                f"{sorted(missing)}"
            )

        records = frame.to_dict(orient="records")

        for record in records:
            timestamp = record.get("timestamp")

            if isinstance(timestamp, pd.Timestamp):
                record["timestamp"] = timestamp.to_pydatetime()
            elif not isinstance(timestamp, datetime):
                raise RuntimeError(
                    "Generation-3 observation timestamp is not datetime"
                )

        rows.extend(records)

    return tuple(rows)


def load_generation3_m145_production_calibration_observation_rows(
) -> tuple[dict[str, object], ...]:
    """Load exact frozen 2015 calibration prior-state observations."""
    document = _load_m144()
    partitions = _observation_partitions(document)
    by_year = {int(item["year"]): item for item in partitions}

    if set(by_year) != set(range(2015, 2026)):
        raise RuntimeError(
            "Generation-3 frozen observation year inventory mismatch"
        )

    path = _verify_partition(
        by_year[2015],
        expected_year=2015,
        expected_role="CALIBRATION_PRIOR_STATE_ONLY",
    )
    frame = pd.read_parquet(path)
    records = frame.to_dict(orient="records")

    for record in records:
        timestamp = record.get("timestamp")
        if isinstance(timestamp, pd.Timestamp):
            record["timestamp"] = timestamp.to_pydatetime()
        elif not isinstance(timestamp, datetime):
            raise RuntimeError(
                "Generation-3 observation timestamp is not datetime"
            )

    return tuple(records)


def _parse_raw_m1_timestamp(value: str) -> datetime:
    try:
        return datetime.strptime(value, "%Y%m%d %H%M%S")
    except ValueError as exc:
        raise RuntimeError(
            "Generation-3 raw M1 timestamp is invalid"
        ) from exc


def _load_raw_m1_partition(path: Path) -> list[dict[str, object]]:
    frame = pd.read_csv(
        path,
        sep=";",
        header=None,
        names=(
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume",
        ),
        dtype={
            "timestamp": str,
            "open": float,
            "high": float,
            "low": float,
            "close": float,
            "volume": float,
        },
    )

    rows: list[dict[str, object]] = []

    for row in frame.itertuples(index=False):
        rows.append(
            {
                "timestamp": _parse_raw_m1_timestamp(row.timestamp),
                "open": float(row.open),
                "high": float(row.high),
                "low": float(row.low),
                "close": float(row.close),
                "volume": float(row.volume),
            }
        )

    return rows


def _canonicalize_exact_duplicate_rows_in_source_order(
    rows: list[dict[str, object]],
) -> list[dict[str, object]]:
    """Apply M110 exact-copy reconciliation without reordering source rows."""
    canonical: list[dict[str, object]] = []
    by_timestamp: dict[object, dict[str, object]] = {}
    payload_fields = ("open", "high", "low", "close", "volume")

    for row in rows:
        timestamp = row["timestamp"]
        prior = by_timestamp.get(timestamp)

        if prior is not None:
            if any(
                prior.get(field) != row.get(field)
                for field in payload_fields
            ):
                raise RuntimeError(
                    "Generation-3 conflicting duplicate timestamp"
                )
            continue

        if canonical and canonical[-1]["timestamp"] >= timestamp:
            raise RuntimeError(
                "Generation-3 production raw bars are not strictly increasing"
            )

        canonical.append(row)
        by_timestamp[timestamp] = row

    return canonical


def load_generation3_m145_production_canonical_bar_rows(
) -> tuple[dict[str, object], ...]:
    """Load exact frozen consolidated 2016-2026 raw M1 source bars."""
    document = _load_m144()
    partitions = _raw_bar_partitions(document)

    by_year = {
        int(item["year"]): item
        for item in partitions
    }

    if set(by_year) != set(GENERATION3_RAW_BAR_RUNTIME_YEARS):
        raise RuntimeError(
            "Generation-3 frozen raw-bar year inventory mismatch"
        )

    rows: list[dict[str, object]] = []

    for year in GENERATION3_RAW_BAR_RUNTIME_YEARS:
        role = (
            GENERATION3_2026_RAW_BAR_ROLE
            if year == 2026
            else "T_PLUS_ONE_ENTRY_AND_BARRIER_BARS"
        )

        path = _verify_partition(
            by_year[year],
            expected_year=year,
            expected_role=role,
        )

        # M144 authorizes only the consolidated yearly path exactly.
        if year == 2026 and path.name != "DAT_ASCII_XAUUSD_M1_2026.csv":
            raise RuntimeError(
                "Generation-3 unauthorized 2026 raw-bar source"
            )

        rows.extend(_load_raw_m1_partition(path))

    canonical = _canonicalize_exact_duplicate_rows_in_source_order(rows)

    # Volume participates in M110 exact-copy reconciliation but is not part of
    # the established public canonical-bar row schema.
    return tuple(
        {
            "timestamp": row["timestamp"],
            "open": row["open"],
            "high": row["high"],
            "low": row["low"],
            "close": row["close"],
        }
        for row in canonical
    )
