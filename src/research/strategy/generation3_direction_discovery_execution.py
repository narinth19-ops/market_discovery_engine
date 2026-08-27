from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Mapping

import pandas as pd

from src.research.strategy.generation3_direction_discovery_runtime import (
    AnnualEvidenceEvaluator,
    EventMaterializer,
    ForwardReturnMaterializer,
)
from src.research.walk_forward.incremental import IncrementalWalkForward


YEARS = tuple(range(2016, 2026))
OBSERVATION_COLUMNS = [
    "timestamp", "atr", "range_compression_ratio_20", "parkinson_volatility_20",
    "breakout_strength_bucket", "pdh_distance_bucket", "session",
]


def canonical_identity(payload: Mapping[str, object], field: str) -> str:
    material = dict(payload)
    material.pop(field, None)
    encoded = json.dumps(
        material, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def load_raw_prices(paths: list[Path]) -> pd.DataFrame:
    if not paths:
        raise ValueError("at least one raw price path is required")

    columns = [
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume",
    ]

    frames = [
        pd.read_csv(
            path,
            sep=";",
            header=None,
            names=columns,
            dtype="string",
        )
        for path in paths
    ]

    raw = pd.concat(
        frames,
        ignore_index=True,
    )

    raw["timestamp"] = pd.to_datetime(
        raw["timestamp"],
        format="%Y%m%d %H%M%S",
        errors="raise",
    )

    payload_columns = [
        "open",
        "high",
        "low",
        "close",
        "volume",
    ]

    duplicated = raw["timestamp"].duplicated(
        keep=False
    )

    if duplicated.any():
        duplicate_rows = raw.loc[
            duplicated,
            ["timestamp", *payload_columns],
        ]

        for timestamp, group in duplicate_rows.groupby(
            "timestamp",
            sort=False,
        ):
            payloads = group[
                payload_columns
            ].drop_duplicates()

            if len(payloads) != 1:
                raise ValueError(
                    "conflicting duplicate timestamp "
                    f"{timestamp.isoformat()}"
                )

        raw = raw.drop_duplicates(
            subset=["timestamp"],
            keep="first",
        )

    raw = (
        raw.sort_values(
            "timestamp",
            kind="stable",
        )
        .reset_index(drop=True)
    )

    raw["close"] = pd.to_numeric(
        raw["close"],
        errors="coerce",
    )

    return raw[
        [
            "timestamp",
            "close",
        ]
    ].copy()


class DirectionDiscoveryExecution:
    def execute(
        self,
        *,
        observations_by_year: Mapping[int, pd.DataFrame],
        raw_prices: pd.DataFrame,
        registry_records: list[dict[str, object]],
        protocol_identities: Mapping[str, str],
        raw_input_identities: list[dict[str, object]],
        runtime_implementation_identities: Mapping[str, str],
        execution_timestamp: str | None = None,
    ) -> dict[str, object]:
        if set(observations_by_year) != set(range(2015, 2026)):
            raise ValueError("observations must contain exactly 2015-2025")
        if len(registry_records) != 11:
            raise ValueError("registry must contain exactly 11 records")
        prepared_by_year = {
            year: _prepare_authorized_observations(frame)
            for year, frame in observations_by_year.items()
        }
        walk_forward = IncrementalWalkForward(collect_outcomes=False)
        transformed_by_year: dict[int, pd.DataFrame] = {}
        walk_forward.transform_and_update_year(2015, prepared_by_year[2015])
        for year in YEARS:
            transformed_by_year[year] = walk_forward.transform_and_update_year(
                year, prepared_by_year[year]
            )
        materializer = EventMaterializer()
        returns = ForwardReturnMaterializer(horizon=10)
        hypothesis_inputs = []
        failure_counts: dict[str, dict[str, int]] = {}
        for record in registry_records:
            hypothesis_id = str(record["generation3_candidate_id"])
            predicates = _parse_pattern(str(record["canonical_pattern"]))
            values_by_year: dict[int, list[float]] = {}
            failure_counts[hypothesis_id] = {}
            for year in YEARS:
                events = materializer.materialize(transformed_by_year[year], predicates)
                joined = returns.materialize(events["timestamp"], raw_prices)
                accepted = joined.loc[joined["failure_reason"].isna(), "forward_return"]
                values_by_year[year] = accepted.astype(float).tolist()
                failures = joined["failure_reason"].dropna().value_counts().to_dict()
                failure_counts[hypothesis_id][str(year)] = int(sum(failures.values()))
            hypothesis_inputs.append((hypothesis_id, values_by_year))
        evaluated = AnnualEvidenceEvaluator().evaluate(hypothesis_inputs)
        records_by_id = {str(record["generation3_candidate_id"]): record for record in registry_records}
        for row in evaluated:
            hypothesis_id = str(row["hypothesis_id"])
            row["canonical_pattern"] = records_by_id[hypothesis_id]["canonical_pattern"]
            row["inadmissible_event_counts_by_year"] = failure_counts[hypothesis_id]
        payload: dict[str, object] = {
            "schema_version": 1,
            "protocol_identities": dict(protocol_identities),
            "family_identity": "sha256:17c97d579a9893cc5de86a073fd93d24dcd0dbc6150b9acbf14b3adb5be5721a",
            "raw_input_identities": raw_input_identities,
            "runtime_implementation_identities": dict(runtime_implementation_identities),
            "execution_timestamp": execution_timestamp or datetime.now(UTC).isoformat(),
            "claim_boundary": "HISTORICAL_DIRECTION_DISCOVERY_CALIBRATION_NOT_INDEPENDENT_VALIDATION",
            "hypotheses": evaluated,
        }
        payload["direction_discovery_result_identity"] = canonical_identity(
            payload, "direction_discovery_result_identity"
        )
        return payload


def materialize_one_shot(payload: Mapping[str, object], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write("\n")


def verify_result(payload: Mapping[str, object]) -> None:
    expected = canonical_identity(payload, "direction_discovery_result_identity")
    if payload.get("direction_discovery_result_identity") != expected:
        raise ValueError("direction discovery result identity mismatch")
    hypotheses = payload.get("hypotheses")
    if not isinstance(hypotheses, list) or len(hypotheses) != 11:
        raise ValueError("direction discovery result must contain 11 hypotheses")


def _parse_pattern(pattern: str) -> dict[str, str]:
    predicates: dict[str, str] = {}
    for conjunct in pattern.split("__"):
        column, separator, value = conjunct.partition("=")
        if not separator or not column or not value or column in predicates:
            raise ValueError(f"invalid canonical pattern: {pattern}")
        predicates[column] = value
    return predicates


def _prepare_authorized_observations(frame: pd.DataFrame) -> pd.DataFrame:
    missing = set(OBSERVATION_COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"observation input missing permitted columns: {sorted(missing)}")
    prepared = frame.loc[:, OBSERVATION_COLUMNS].copy()
    prepared["timestamp"] = pd.to_datetime(prepared["timestamp"])
    prepared["entry_time"] = prepared["timestamp"]
    prepared["weekday"] = prepared["timestamp"].dt.day_name()
    prepared["session"] = prepared["session"].replace(
        {"Asia": "asia", "London": "london", "NewYork": "new_york"}
    )
    return prepared.loc[prepared["atr"].notna()].copy()
