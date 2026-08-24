from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
import math
from typing import Iterable

import numpy as np
from scipy.special import betaincinv

from ..self_normalized_reference_law import (
    REFERENCE_LAW_VERSION,
    PrecisionPolicy,
    certified_upper_critical_value,
)
from .mandatory_design_manifest import (
    MANDATORY_DESIGNS,
    PROTOCOL_VERSION,
    SENTINEL_DESIGN_IDS,
    MandatoryDesign,
)
from .primitives import validation_rng


LEVEL1_REPLICATION_COUNT = 1_000_000
DIAGNOSTIC_TAIL_LEVELS = (
    0.05,
    0.01,
    0.005,
    0.001,
    0.05 / 100,
    0.05 / 200,
    0.05 / 374,
)
RUNNER_VERSION = "ADR0005_D37_LEVEL1_SENTINEL_V1"
_CELL_COUNT = 70
_DIAGNOSTIC_FAMILY_ALPHA = 0.01
_GROSS_INFLATION_FACTOR = 1.50


def materialize_sentinel_designs() -> tuple[MandatoryDesign, ...]:
    by_id = {design.design_id: design for design in MANDATORY_DESIGNS}
    return tuple(by_id[design_id] for design_id in SENTINEL_DESIGN_IDS)


def conservative_rejection(
    statistic: float,
    *,
    critical_lower: float,
    critical_upper: float,
) -> bool:
    del critical_lower
    return statistic > critical_upper


def classify_diagnostic_cell(
    *,
    lower: float,
    upper: float,
    nominal: float,
) -> str:
    ceiling = _GROSS_INFLATION_FACTOR * nominal
    if upper <= ceiling:
        return "CLEAR_PASS"
    if lower > ceiling:
        return "CLEAR_FAIL"
    return "INCONCLUSIVE"


def _exact_interval(successes: int, trials: int) -> tuple[float, float]:
    alpha = _DIAGNOSTIC_FAMILY_ALPHA / _CELL_COUNT
    lower = (
        0.0
        if successes == 0
        else float(betaincinv(successes, trials - successes + 1, alpha / 2))
    )
    upper = (
        1.0
        if successes == trials
        else float(
            betaincinv(successes + 1, trials - successes, 1 - alpha / 2)
        )
    )
    return lower, upper


@dataclass(frozen=True)
class SentinelTailCell:
    nominal_tail: float
    valid_count: int
    rejection_count: int
    empirical_rate: float
    interval_lower: float
    interval_upper: float
    empirical_nominal_ratio: float
    status: str


@dataclass(frozen=True)
class SentinelDesignResult:
    protocol_version: str
    runner_version: str
    design_id: str
    design_identity: str
    replication_count: int
    valid_count: int
    non_evaluable_count: int
    reference_law_version: str
    cells: tuple[SentinelTailCell, ...]
    result_identity: str

    def __post_init__(self) -> None:
        design = next(
            (item for item in MANDATORY_DESIGNS if item.design_id == self.design_id),
            None,
        )
        if design is None or design.design_identity != self.design_identity:
            raise ValueError("design identity does not match mandatory manifest")
        if self.valid_count + self.non_evaluable_count != self.replication_count:
            raise ValueError("replication accounting is incomplete")
        expected = _result_identity(
            protocol_version=self.protocol_version,
            runner_version=self.runner_version,
            design_id=self.design_id,
            design_identity=self.design_identity,
            replication_count=self.replication_count,
            valid_count=self.valid_count,
            non_evaluable_count=self.non_evaluable_count,
            reference_law_version=self.reference_law_version,
            cells=self.cells,
        )
        if self.result_identity != expected:
            raise ValueError("result identity does not match diagnostic facts")


def _result_identity(
    *,
    protocol_version: str,
    runner_version: str,
    design_id: str,
    design_identity: str,
    replication_count: int,
    valid_count: int,
    non_evaluable_count: int,
    reference_law_version: str,
    cells: tuple[SentinelTailCell, ...],
) -> str:
    payload = {
        "protocol_version": protocol_version,
        "runner_version": runner_version,
        "design_id": design_id,
        "design_identity": design_identity,
        "replication_count": replication_count,
        "valid_count": valid_count,
        "non_evaluable_count": non_evaluable_count,
        "reference_law_version": reference_law_version,
        "cells": [vars(cell) for cell in cells],
    }
    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


@lru_cache(maxsize=1)
def _critical_intervals() -> tuple[tuple[float, float, float], ...]:
    policy = PrecisionPolicy(initial_bits=128, growth_factor=2, maximum_bits=1024)
    values = []
    for level in DIAGNOSTIC_TAIL_LEVELS:
        interval = certified_upper_critical_value(
            level,
            probability_tolerance=1e-8,
            precision_policy=policy,
        )
        values.append(
            (level, interval.lower_critical_value, interval.upper_critical_value)
        )
    return tuple(values)


def _regular_support(count: int) -> np.ndarray:
    indices = np.floor(np.arange(count) * 36 / count).astype(int)
    mask = np.zeros(36, dtype=bool)
    mask[indices] = True
    return mask


def _fixed_support(design: MandatoryDesign, rows: int) -> np.ndarray:
    if design.support_family == "S1":
        base = np.ones(36, dtype=bool)
    elif design.support_family == "S2":
        base = _regular_support(design.supported_month_count)
    elif design.support_family == "S3":
        n = design.supported_month_count
        first = (n + 1) // 2
        base = np.zeros(36, dtype=bool)
        base[:first] = True
        base[36 - (n - first):] = True
    elif design.support_family == "S9":
        base = np.zeros(36, dtype=bool)
        base[:design.supported_month_count] = True
    else:
        raise ValueError("sentinel support family requires latent generation")
    return np.broadcast_to(base, (rows, 36))


def _stationary_ar1(
    rng: np.random.Generator,
    rows: int,
    rho: float,
) -> np.ndarray:
    innovations = rng.standard_normal((rows, 36))
    return _stationary_ar1_from_innovations(innovations, rho)


def _stationary_ar1_from_innovations(
    innovations: np.ndarray,
    rho: float,
) -> np.ndarray:
    values = np.empty_like(innovations)
    values[:, 0] = innovations[:, 0]
    scale = math.sqrt(1 - rho * rho)
    for month in range(1, 36):
        values[:, month] = (
            rho * values[:, month - 1]
            + scale * innovations[:, month]
        )
    return values


def _garch11(rng: np.random.Generator, rows: int) -> np.ndarray:
    z = rng.standard_normal((rows, 36))
    values = np.empty_like(z)
    variance = np.ones(rows)
    previous = np.zeros(rows)
    for month in range(36):
        if month:
            variance = 0.05 + 0.10 * previous * previous + 0.85 * variance
        values[:, month] = np.sqrt(variance) * z[:, month]
        previous = values[:, month]
    return values


def _generate(
    design: MandatoryDesign,
    rng: np.random.Generator,
    rows: int,
) -> tuple[np.ndarray, np.ndarray]:
    family = design.dgp_family
    if family == "N1":
        outcomes = rng.standard_normal((rows, 36))
    elif family == "N3":
        outcomes = rng.standard_t(5, size=(rows, 36)) / math.sqrt(5 / 3)
    elif family in {"N4", "N5"}:
        rho = dict(design.dependence_parameters)["rho"]
        outcomes = _stationary_ar1(rng, rows, float(rho))
    elif family == "N7":
        scales = np.resize(np.array((0.75, 1.25)), 36)
        outcomes = rng.standard_normal((rows, 36)) * scales
    elif family == "N8":
        outcomes = _garch11(rng, rows)
    elif family == "N10":
        draws = rng.standard_normal((rows, 72))
        states = _stationary_ar1_from_innovations(draws[:, :36], 0.5)
        outcomes = np.exp(0.25 * states) * draws[:, 36:]
        selected = np.argpartition(states, -24, axis=1)[:, -24:]
        support = np.zeros((rows, 36), dtype=bool)
        np.put_along_axis(support, selected, True, axis=1)
        return outcomes, support
    elif family == "N11":
        outcomes = 1e-6 * rng.standard_normal((rows, 36))
    else:
        raise ValueError("unsupported Level-1 sentinel DGP")
    return outcomes, _fixed_support(design, rows)


def _statistics(
    outcomes: np.ndarray,
    support: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    scores = np.where(support, outcomes, 0.0)
    means = scores.mean(axis=1)
    cumulative = np.cumsum(scores - means[:, None], axis=1)
    normalizer = np.sum(cumulative * cumulative, axis=1) / (36 * 36)
    valid = np.isfinite(normalizer) & (normalizer > 0) & np.isfinite(means)
    statistics = np.full(len(means), np.nan)
    statistics[valid] = 6 * means[valid] / np.sqrt(normalizer[valid])
    valid &= np.isfinite(statistics)
    return statistics, valid


class SentinelCalibrationRunner:
    def __init__(
        self,
        *,
        replication_count: int,
        shard_count: int,
        chunk_size: int,
    ) -> None:
        for name, value in (
            ("replication_count", replication_count),
            ("shard_count", shard_count),
            ("chunk_size", chunk_size),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        self.replication_count = replication_count
        self.shard_count = shard_count
        self.chunk_size = chunk_size

    def run_design(
        self,
        design: MandatoryDesign,
        *,
        shard_order: tuple[int, ...] | None = None,
    ) -> SentinelDesignResult:
        if design.design_id not in SENTINEL_DESIGN_IDS:
            raise ValueError("design is not a frozen Level-1 sentinel")
        order = shard_order or tuple(range(self.shard_count))
        if tuple(sorted(order)) != tuple(range(self.shard_count)):
            raise ValueError("shard_order must be a permutation of all shards")
        base, remainder = divmod(self.replication_count, self.shard_count)
        rejection_counts = np.zeros(len(DIAGNOSTIC_TAIL_LEVELS), dtype=np.int64)
        valid_count = 0
        criticals = _critical_intervals()
        for shard in order:
            shard_size = base + (1 if shard < remainder else 0)
            rng = validation_rng(
                protocol_version=PROTOCOL_VERSION,
                design_identity=design.design_identity,
                shard_identity=f"level1-shard-{shard:04d}",
            )
            remaining = shard_size
            while remaining:
                size = min(remaining, self.chunk_size)
                outcomes, support = _generate(design, rng, size)
                statistics, valid = _statistics(outcomes, support)
                valid_statistics = statistics[valid]
                valid_count += len(valid_statistics)
                for index, (_, lower, upper) in enumerate(criticals):
                    del lower
                    rejection_counts[index] += np.count_nonzero(valid_statistics > upper)
                remaining -= size

        cells = []
        for level, rejections in zip(DIAGNOSTIC_TAIL_LEVELS, rejection_counts):
            count = int(rejections)
            lower, upper = _exact_interval(count, valid_count)
            empirical = count / valid_count if valid_count else math.nan
            cells.append(
                SentinelTailCell(
                    nominal_tail=level,
                    valid_count=valid_count,
                    rejection_count=count,
                    empirical_rate=empirical,
                    interval_lower=lower,
                    interval_upper=upper,
                    empirical_nominal_ratio=empirical / level,
                    status=classify_diagnostic_cell(
                        lower=lower,
                        upper=upper,
                        nominal=level,
                    ),
                )
            )
        cells_tuple = tuple(cells)
        non_evaluable_count = self.replication_count - valid_count
        identity = _result_identity(
            protocol_version=PROTOCOL_VERSION,
            runner_version=RUNNER_VERSION,
            design_id=design.design_id,
            design_identity=design.design_identity,
            replication_count=self.replication_count,
            valid_count=valid_count,
            non_evaluable_count=non_evaluable_count,
            reference_law_version=REFERENCE_LAW_VERSION,
            cells=cells_tuple,
        )
        return SentinelDesignResult(
            protocol_version=PROTOCOL_VERSION,
            runner_version=RUNNER_VERSION,
            design_id=design.design_id,
            design_identity=design.design_identity,
            replication_count=self.replication_count,
            valid_count=valid_count,
            non_evaluable_count=non_evaluable_count,
            reference_law_version=REFERENCE_LAW_VERSION,
            cells=cells_tuple,
            result_identity=identity,
        )


__all__ = (
    "DIAGNOSTIC_TAIL_LEVELS",
    "LEVEL1_REPLICATION_COUNT",
    "SentinelCalibrationRunner",
    "SentinelDesignResult",
    "SentinelTailCell",
    "classify_diagnostic_cell",
    "conservative_rejection",
    "materialize_sentinel_designs",
)
