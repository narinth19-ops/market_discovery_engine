"""Identity-bound artifacts for target-independent D1 synthetic evidence."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
import json
import math
from typing import Mapping

from scipy.stats import beta

from .generation2d_d1_synthetic_core import (
    GENERATION2D_D1_CALIBRATION_REPLICATION_COUNT,
    GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE,
    GENERATION2D_D1_CONFIDENCE_LEVEL,
    GENERATION2D_D1_ORDINARY_CELLS,
    GENERATION2D_D1_VALIDATION_SEED_NAMESPACE,
    Generation2DD1FailClosed,
    ceiling_empirical_order_statistic,
)


GENERATION2D_D1_VALIDATION_REPLICATION_COUNT = 50_000
GENERATION2D_D1_MC_FAMILY_ALPHA = 0.05
GENERATION2D_D1_MC_PER_CELL_ALPHA = GENERATION2D_D1_MC_FAMILY_ALPHA / 19


@dataclass(frozen=True)
class Generation2DD1CalibrationCellResult:
    cell_id: str
    valid_statistic_count: int
    fail_closed_count: int
    quantile: float


@dataclass(frozen=True)
class Generation2DD1CalibrationArtifact:
    schema_version: int
    calibration_seed_namespace: str
    confidence_level: str
    replication_count_per_cell: int
    cells: tuple[Generation2DD1CalibrationCellResult, ...]
    critical_value: float
    artifact_identity: str


@dataclass(frozen=True)
class Generation2DD1ValidationCellResult:
    cell_id: str
    success_count: int
    replication_count: int
    clopper_pearson_lower_bound: float
    passed: bool


@dataclass(frozen=True)
class Generation2DD1ValidationArtifact:
    schema_version: int
    validation_seed_namespace: str
    calibration_artifact_identity: str
    locked_critical_value: float
    ordinary_cells: tuple[Generation2DD1ValidationCellResult, ...]
    exact_zero_fail_closed_count: int
    exact_zero_replication_count: int
    exact_zero_all_fail_closed: bool
    ordinary_family_passed: bool
    certification_passed: bool
    artifact_identity: str


def _json_value(value: object) -> object:
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("artifact float must be finite")
        return {"float64_hex": value.hex()}
    if isinstance(value, dict):
        return {key: _json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(item) for item in value]
    return value


def _identity(preimage: Mapping[str, object]) -> str:
    canonical = json.dumps(
        _json_value(dict(preimage)),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return "sha256:" + sha256(canonical).hexdigest()


def _artifact_preimage(artifact: object) -> dict[str, object]:
    value = asdict(artifact)
    value.pop("artifact_identity")
    return value


def materialize_generation2d_d1_calibration_artifact(
    *,
    statistics_by_cell: Mapping[str, tuple[float | None, ...]],
    enforce_production_count: bool = True,
) -> Generation2DD1CalibrationArtifact:
    expected_ids = tuple(cell.cell_id for cell in GENERATION2D_D1_ORDINARY_CELLS)
    if not isinstance(statistics_by_cell, Mapping) or set(statistics_by_cell) != set(
        expected_ids
    ):
        raise ValueError("calibration family must contain exact 19 ordinary cells")
    counts = {len(statistics_by_cell[cell_id]) for cell_id in expected_ids}
    if len(counts) != 1:
        raise ValueError("calibration cells must have equal frozen count")
    replication_count = counts.pop()
    if enforce_production_count and replication_count != (
        GENERATION2D_D1_CALIBRATION_REPLICATION_COUNT
    ):
        raise ValueError("production calibration requires exactly 100000 statistics per cell")
    rows: list[Generation2DD1CalibrationCellResult] = []
    for cell_id in expected_ids:
        statistics = statistics_by_cell[cell_id]
        quantile = ceiling_empirical_order_statistic(
            statistics,
            confidence=GENERATION2D_D1_CONFIDENCE_LEVEL,
        )
        rows.append(
            Generation2DD1CalibrationCellResult(
                cell_id=cell_id,
                valid_statistic_count=len(statistics),
                fail_closed_count=0,
                quantile=quantile,
            )
        )
    critical_value = max(row.quantile for row in rows)
    values = {
        "schema_version": 1,
        "calibration_seed_namespace": GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE,
        "confidence_level": str(GENERATION2D_D1_CONFIDENCE_LEVEL),
        "replication_count_per_cell": replication_count,
        "cells": tuple(rows),
        "critical_value": critical_value,
    }
    return Generation2DD1CalibrationArtifact(
        **values,
        artifact_identity=_identity(
            {
                **values,
                "cells": [asdict(row) for row in rows],
            }
        ),
    )


def verify_generation2d_d1_calibration_artifact(
    artifact: Generation2DD1CalibrationArtifact,
) -> None:
    if type(artifact) is not Generation2DD1CalibrationArtifact:
        raise TypeError("calibration artifact has wrong type")
    expected_ids = tuple(cell.cell_id for cell in GENERATION2D_D1_ORDINARY_CELLS)
    if tuple(row.cell_id for row in artifact.cells) != expected_ids:
        raise ValueError("calibration artifact family mismatch")
    if any(row.fail_closed_count != 0 for row in artifact.cells):
        raise Generation2DD1FailClosed("calibration artifact contains failed draws")
    if artifact.critical_value != max(row.quantile for row in artifact.cells):
        raise ValueError("critical value is not worst-cell quantile")
    if artifact.artifact_identity != _identity(_artifact_preimage(artifact)):
        raise ValueError("calibration artifact identity mismatch")


def _clopper_pearson_lower(success_count: int, replication_count: int) -> float:
    if success_count == 0:
        return 0.0
    return float(
        beta.ppf(
            GENERATION2D_D1_MC_PER_CELL_ALPHA,
            success_count,
            replication_count - success_count + 1,
        )
    )


def materialize_generation2d_d1_validation_artifact(
    *,
    calibration_artifact: Generation2DD1CalibrationArtifact,
    ordinary_success_counts: Mapping[str, int],
    ordinary_replication_count: int,
    exact_zero_fail_closed_count: int,
    enforce_production_counts: bool = True,
) -> Generation2DD1ValidationArtifact:
    verify_generation2d_d1_calibration_artifact(calibration_artifact)
    expected_ids = tuple(cell.cell_id for cell in GENERATION2D_D1_ORDINARY_CELLS)
    if not isinstance(ordinary_success_counts, Mapping) or set(
        ordinary_success_counts
    ) != set(expected_ids):
        raise ValueError("validation family must contain exact 19 ordinary cells")
    if enforce_production_counts and ordinary_replication_count != (
        GENERATION2D_D1_VALIDATION_REPLICATION_COUNT
    ):
        raise ValueError("production validation requires exactly 50000 replications")
    if ordinary_replication_count <= 0:
        raise ValueError("ordinary_replication_count must be positive")
    boundary_count = (
        GENERATION2D_D1_VALIDATION_REPLICATION_COUNT
        if enforce_production_counts
        else ordinary_replication_count
    )
    if exact_zero_fail_closed_count != boundary_count:
        raise Generation2DD1FailClosed("exact-zero cell must fail closed on every replication")
    rows: list[Generation2DD1ValidationCellResult] = []
    for cell_id in expected_ids:
        success_count = ordinary_success_counts[cell_id]
        if not isinstance(success_count, int) or not 0 <= success_count <= ordinary_replication_count:
            raise ValueError("invalid validation success count")
        lower = _clopper_pearson_lower(success_count, ordinary_replication_count)
        rows.append(
            Generation2DD1ValidationCellResult(
                cell_id=cell_id,
                success_count=success_count,
                replication_count=ordinary_replication_count,
                clopper_pearson_lower_bound=lower,
                passed=lower >= float(GENERATION2D_D1_CONFIDENCE_LEVEL),
            )
        )
    ordinary_passed = all(row.passed for row in rows)
    values = {
        "schema_version": 1,
        "validation_seed_namespace": GENERATION2D_D1_VALIDATION_SEED_NAMESPACE,
        "calibration_artifact_identity": calibration_artifact.artifact_identity,
        "locked_critical_value": calibration_artifact.critical_value,
        "ordinary_cells": tuple(rows),
        "exact_zero_fail_closed_count": exact_zero_fail_closed_count,
        "exact_zero_replication_count": boundary_count,
        "exact_zero_all_fail_closed": True,
        "ordinary_family_passed": ordinary_passed,
        "certification_passed": ordinary_passed,
    }
    return Generation2DD1ValidationArtifact(
        **values,
        artifact_identity=_identity(
            {
                **values,
                "ordinary_cells": [asdict(row) for row in rows],
            }
        ),
    )


def verify_generation2d_d1_validation_artifact(
    artifact: Generation2DD1ValidationArtifact,
    *,
    calibration_artifact: Generation2DD1CalibrationArtifact,
) -> None:
    if type(artifact) is not Generation2DD1ValidationArtifact:
        raise TypeError("validation artifact has wrong type")
    verify_generation2d_d1_calibration_artifact(calibration_artifact)
    if artifact.calibration_artifact_identity != calibration_artifact.artifact_identity:
        raise ValueError("validation calibration identity mismatch")
    if artifact.locked_critical_value != calibration_artifact.critical_value:
        raise ValueError("post-calibration critical value modification")
    expected_ids = tuple(cell.cell_id for cell in GENERATION2D_D1_ORDINARY_CELLS)
    if tuple(row.cell_id for row in artifact.ordinary_cells) != expected_ids:
        raise ValueError("validation artifact family mismatch")
    if not artifact.exact_zero_all_fail_closed or (
        artifact.exact_zero_fail_closed_count != artifact.exact_zero_replication_count
    ):
        raise Generation2DD1FailClosed("exact-zero certification mismatch")
    if artifact.ordinary_family_passed != all(row.passed for row in artifact.ordinary_cells):
        raise ValueError("ordinary conjunctive certification mismatch")
    if artifact.certification_passed != artifact.ordinary_family_passed:
        raise ValueError("validation certification mismatch")
    if artifact.artifact_identity != _identity(_artifact_preimage(artifact)):
        raise ValueError("validation artifact identity mismatch")
