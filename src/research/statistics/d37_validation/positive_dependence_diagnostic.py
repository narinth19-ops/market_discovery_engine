from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
import math

import numpy as np
from scipy.special import betaincinv

from ..self_normalized_mean import SelfNormalizedMeanStatistic
from ..self_normalized_reference_law import (
    PrecisionPolicy,
    certified_upper_critical_value,
)
from .mandatory_design_manifest import PROTOCOL_VERSION
from .primitives import validation_rng


ROOT_CAUSE_REPLICATION_COUNT = 250_000
ROOT_CAUSE_RHO_GRID = (0.0, 0.25, 0.50, 0.70)
ROOT_CAUSE_T_GRID = (36, 72, 144, 288, 576)
ROOT_CAUSE_TAILS = (0.05, 0.01, 0.001, 0.05 / 374)
ROOT_CAUSE_QUANTILE_TAILS = (0.05, 0.01, 0.005, 0.001, 0.05 / 374)
DIAGNOSTIC_VERSION = "ADR0005_D37_LEVEL1_1_POSITIVE_DEPENDENCE_V1"
_GRID_CELL_COUNT = len(ROOT_CAUSE_RHO_GRID) * len(ROOT_CAUSE_T_GRID) * len(
    ROOT_CAUSE_TAILS
)
_GRID_FAMILY_ALPHA = 0.01


def _identity(payload: object) -> str:
    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _ar1_from_innovations(innovations: np.ndarray, rho: float) -> np.ndarray:
    values = np.empty_like(innovations)
    values[:, 0] = innovations[:, 0]
    scale = math.sqrt(1.0 - rho * rho)
    for month in range(1, innovations.shape[1]):
        values[:, month] = (
            rho * values[:, month - 1]
            + scale * innovations[:, month]
        )
    return values


def _regular_24_of_36(rows: int) -> np.ndarray:
    indices = np.floor(np.arange(24) * 36 / 24).astype(int)
    mask = np.zeros(36, dtype=bool)
    mask[indices] = True
    return np.broadcast_to(mask, (rows, 36))


def _support_mask(support: str, rows: int, lattice_length: int) -> np.ndarray:
    if support == "FULL":
        return np.ones((rows, lattice_length), dtype=bool)
    if support == "REGULAR_24_OF_36" and lattice_length == 36:
        return _regular_24_of_36(rows)
    raise ValueError("support must be FULL or REGULAR_24_OF_36 at T=36")


def _statistics(
    outcomes: np.ndarray,
    support: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    lattice_length = outcomes.shape[1]
    scores = np.where(support, outcomes, 0.0)
    means = scores.mean(axis=1)
    cumulative = np.cumsum(scores - means[:, None], axis=1)
    normalizers = np.sum(cumulative * cumulative, axis=1) / (
        lattice_length * lattice_length
    )
    valid = (
        np.isfinite(means)
        & np.isfinite(normalizers)
        & (normalizers > 0)
    )
    statistics = np.full(len(means), np.nan)
    statistics[valid] = (
        math.sqrt(lattice_length)
        * means[valid]
        / np.sqrt(normalizers[valid])
    )
    valid &= np.isfinite(statistics)
    return statistics, valid, cumulative, normalizers


def _exact_interval(successes: int, trials: int) -> tuple[float, float]:
    alpha = _GRID_FAMILY_ALPHA / _GRID_CELL_COUNT
    lower = (
        0.0
        if successes == 0
        else float(betaincinv(successes, trials - successes + 1, alpha / 2))
    )
    upper = (
        1.0
        if successes == trials
        else float(betaincinv(successes + 1, trials - successes, 1 - alpha / 2))
    )
    return lower, upper


@lru_cache(maxsize=1)
def _critical_intervals() -> tuple[tuple[float, float, float], ...]:
    policy = PrecisionPolicy(initial_bits=128, growth_factor=2, maximum_bits=1024)
    result = []
    for tail in ROOT_CAUSE_QUANTILE_TAILS:
        interval = certified_upper_critical_value(
            tail,
            probability_tolerance=1e-8,
            precision_policy=policy,
        )
        result.append(
            (
                tail,
                interval.lower_critical_value,
                interval.upper_critical_value,
            )
        )
    return tuple(result)


@dataclass(frozen=True)
class DiagnosticRejectionCell:
    nominal_tail: float
    rejection_count: int
    empirical_rate: float
    interval_lower: float
    interval_upper: float
    empirical_nominal_ratio: float
    status: str


@dataclass(frozen=True)
class DiagnosticQuantileCell:
    probability: float
    empirical_quantile: float
    critical_lower: float
    critical_upper: float
    difference_from_upper: float
    relative_distortion_from_upper: float


@dataclass(frozen=True)
class PositiveDependenceCellResult:
    protocol_version: str
    diagnostic_version: str
    rho: float
    lattice_length: int
    support: str
    replication_count: int
    valid_count: int
    non_evaluable_count: int
    rejection_cells: tuple[DiagnosticRejectionCell, ...]
    quantile_cells: tuple[DiagnosticQuantileCell, ...]
    result_identity: str

    def __post_init__(self) -> None:
        facts = {
            name: value
            for name, value in vars(self).items()
            if name != "result_identity"
        }
        facts["rejection_cells"] = [vars(cell) for cell in self.rejection_cells]
        facts["quantile_cells"] = [vars(cell) for cell in self.quantile_cells]
        if self.valid_count + self.non_evaluable_count != self.replication_count:
            raise ValueError("replication accounting is incomplete")
        if self.result_identity != _identity(facts):
            raise ValueError("result identity does not match diagnostic facts")


class PositiveDependenceDiagnosticRunner:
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

    def run_cell(
        self,
        *,
        rho: float,
        lattice_length: int,
        support: str,
    ) -> PositiveDependenceCellResult:
        if rho not in ROOT_CAUSE_RHO_GRID:
            raise ValueError("rho is outside the frozen diagnostic grid")
        if lattice_length not in ROOT_CAUSE_T_GRID:
            raise ValueError("lattice_length is outside the frozen diagnostic grid")
        cell_identity = _identity(
            {
                "diagnostic_version": DIAGNOSTIC_VERSION,
                "rho": rho,
                "lattice_length": lattice_length,
                "support": support,
            }
        )
        base, remainder = divmod(self.replication_count, self.shard_count)
        rejection_counts = np.zeros(len(ROOT_CAUSE_TAILS), dtype=np.int64)
        collected: list[np.ndarray] = []
        valid_count = 0
        critical_by_tail = {
            tail: (lower, upper)
            for tail, lower, upper in _critical_intervals()
        }
        for shard in range(self.shard_count):
            shard_size = base + (1 if shard < remainder else 0)
            rng = validation_rng(
                protocol_version=PROTOCOL_VERSION,
                design_identity=cell_identity,
                shard_identity=f"root-cause-shard-{shard:04d}",
            )
            remaining = shard_size
            while remaining:
                rows = min(remaining, self.chunk_size)
                innovations = rng.standard_normal((rows, lattice_length))
                outcomes = _ar1_from_innovations(innovations, rho)
                mask = _support_mask(support, rows, lattice_length)
                statistics, valid, _, _ = _statistics(outcomes, mask)
                selected = statistics[valid]
                collected.append(selected)
                valid_count += len(selected)
                for index, tail in enumerate(ROOT_CAUSE_TAILS):
                    upper = critical_by_tail[tail][1]
                    rejection_counts[index] += np.count_nonzero(selected > upper)
                remaining -= rows
        values = np.concatenate(collected) if collected else np.array(())
        rejection_cells = []
        for tail, raw_count in zip(ROOT_CAUSE_TAILS, rejection_counts):
            count = int(raw_count)
            lower, upper = _exact_interval(count, valid_count)
            rate = count / valid_count
            ceiling = 1.5 * tail
            status = (
                "CLEAR_PASS"
                if upper <= ceiling
                else "CLEAR_FAIL"
                if lower > ceiling
                else "INCONCLUSIVE"
            )
            rejection_cells.append(
                DiagnosticRejectionCell(
                    nominal_tail=tail,
                    rejection_count=count,
                    empirical_rate=rate,
                    interval_lower=lower,
                    interval_upper=upper,
                    empirical_nominal_ratio=rate / tail,
                    status=status,
                )
            )
        ordered = np.sort(values)
        quantile_cells = []
        for tail, lower, upper in _critical_intervals():
            probability = 1.0 - tail
            index = math.ceil(probability * valid_count) - 1
            empirical = float(ordered[index])
            difference = empirical - upper
            quantile_cells.append(
                DiagnosticQuantileCell(
                    probability=probability,
                    empirical_quantile=empirical,
                    critical_lower=lower,
                    critical_upper=upper,
                    difference_from_upper=difference,
                    relative_distortion_from_upper=difference / upper,
                )
            )
        facts = {
            "protocol_version": PROTOCOL_VERSION,
            "diagnostic_version": DIAGNOSTIC_VERSION,
            "rho": rho,
            "lattice_length": lattice_length,
            "support": support,
            "replication_count": self.replication_count,
            "valid_count": valid_count,
            "non_evaluable_count": self.replication_count - valid_count,
            "rejection_cells": [vars(cell) for cell in rejection_cells],
            "quantile_cells": [vars(cell) for cell in quantile_cells],
        }
        return PositiveDependenceCellResult(
            protocol_version=PROTOCOL_VERSION,
            diagnostic_version=DIAGNOSTIC_VERSION,
            rho=rho,
            lattice_length=lattice_length,
            support=support,
            replication_count=self.replication_count,
            valid_count=valid_count,
            non_evaluable_count=self.replication_count - valid_count,
            rejection_cells=tuple(rejection_cells),
            quantile_cells=tuple(quantile_cells),
            result_identity=_identity(facts),
        )


@dataclass(frozen=True)
class Ar1GeneratorAudit:
    rho: float
    lattice_length: int
    replication_count: int
    empirical_mean: float
    empirical_variance: float
    empirical_autocorrelations: tuple[float, ...]
    target_autocorrelations: tuple[float, ...]
    innovation_mean: float
    innovation_variance: float
    innovation_lag1_correlation: float
    innovation_previous_state_correlation: float
    initial_mean: float
    initial_variance: float


def audit_ar1_generator(
    *,
    rho: float,
    lattice_length: int,
    replication_count: int,
    chunk_size: int,
) -> Ar1GeneratorAudit:
    rng = validation_rng(
        protocol_version=PROTOCOL_VERSION,
        design_identity=_identity(
            {
                "diagnostic_version": DIAGNOSTIC_VERSION,
                "audit": "AR1_GENERATOR",
                "rho": rho,
                "lattice_length": lattice_length,
            }
        ),
        shard_identity="generator-audit-0000",
    )
    values_parts = []
    innovation_parts = []
    remaining = replication_count
    while remaining:
        rows = min(remaining, chunk_size)
        innovations = rng.standard_normal((rows, lattice_length))
        innovation_parts.append(innovations)
        values_parts.append(_ar1_from_innovations(innovations, rho))
        remaining -= rows
    values = np.concatenate(values_parts)
    innovations = np.concatenate(innovation_parts)
    centered = values - values.mean()
    variance = float(np.mean(centered * centered))
    autocorrelations = []
    for lag in range(1, 11):
        left = values[:, :-lag].ravel()
        right = values[:, lag:].ravel()
        autocorrelations.append(float(np.corrcoef(left, right)[0, 1]))
    innovation_previous_state = np.corrcoef(
        innovations[:, 1:].ravel(), values[:, :-1].ravel()
    )[0, 1]
    return Ar1GeneratorAudit(
        rho=rho,
        lattice_length=lattice_length,
        replication_count=replication_count,
        empirical_mean=float(values.mean()),
        empirical_variance=variance,
        empirical_autocorrelations=tuple(autocorrelations),
        target_autocorrelations=tuple(rho**lag for lag in range(1, 11)),
        innovation_mean=float(innovations.mean()),
        innovation_variance=float(innovations.var()),
        innovation_lag1_correlation=float(
            np.corrcoef(innovations[:, :-1].ravel(), innovations[:, 1:].ravel())[0, 1]
        ),
        innovation_previous_state_correlation=float(innovation_previous_state),
        initial_mean=float(values[:, 0].mean()),
        initial_variance=float(values[:, 0].var()),
    )


@dataclass(frozen=True)
class StatisticPathAudit:
    path_count: int
    non_evaluable_count: int
    maximum_score_mean_error: float
    maximum_cumulative_error: float
    maximum_normalizer_error: float
    maximum_statistic_error: float


def audit_statistic_paths(
    *,
    rho: float,
    lattice_length: int,
    path_count: int,
    support: str,
) -> StatisticPathAudit:
    rng = validation_rng(
        protocol_version=PROTOCOL_VERSION,
        design_identity=_identity(
            {
                "diagnostic_version": DIAGNOSTIC_VERSION,
                "audit": "STATISTIC_PATHS",
                "rho": rho,
                "lattice_length": lattice_length,
                "support": support,
            }
        ),
        shard_identity="statistic-audit-0000",
    )
    outcomes = _ar1_from_innovations(
        rng.standard_normal((path_count, lattice_length)), rho
    )
    mask = _support_mask(support, path_count, lattice_length)
    vector_statistics, valid, vector_cumulative, vector_normalizers = _statistics(
        outcomes, mask
    )
    statistic = SelfNormalizedMeanStatistic()
    mean_errors = []
    cumulative_errors = []
    normalizer_errors = []
    statistic_errors = []
    for index in range(path_count):
        score_values = [
            float(value) if selected else None
            for value, selected in zip(outcomes[index], mask[index])
        ]
        public = statistic.compute(score_values, lattice_length=lattice_length)
        scalar_scores = [0.0 if value is None else value for value in score_values]
        scalar_mean = math.fsum(scalar_scores) / lattice_length
        running = 0.0
        scalar_cumulative = []
        for value in scalar_scores:
            running += value - scalar_mean
            scalar_cumulative.append(running)
        scalar_normalizer = math.fsum(x * x for x in scalar_cumulative) / (
            lattice_length * lattice_length
        )
        scalar_statistic = (
            math.sqrt(lattice_length) * scalar_mean / math.sqrt(scalar_normalizer)
        )
        mean_errors.append(abs(public.score_mean - scalar_mean))
        cumulative_errors.append(
            float(
                np.max(
                    np.abs(
                        vector_cumulative[index]
                        - np.asarray(scalar_cumulative)
                    )
                )
            )
        )
        normalizer_errors.append(abs(vector_normalizers[index] - scalar_normalizer))
        statistic_errors.append(abs(vector_statistics[index] - scalar_statistic))
        statistic_errors.append(abs(public.statistic - scalar_statistic))
    return StatisticPathAudit(
        path_count=path_count,
        non_evaluable_count=int(np.count_nonzero(~valid)),
        maximum_score_mean_error=max(mean_errors),
        maximum_cumulative_error=max(cumulative_errors),
        maximum_normalizer_error=max(normalizer_errors),
        maximum_statistic_error=max(statistic_errors),
    )


__all__ = (
    "DIAGNOSTIC_VERSION",
    "ROOT_CAUSE_QUANTILE_TAILS",
    "ROOT_CAUSE_REPLICATION_COUNT",
    "ROOT_CAUSE_RHO_GRID",
    "ROOT_CAUSE_T_GRID",
    "ROOT_CAUSE_TAILS",
    "Ar1GeneratorAudit",
    "DiagnosticQuantileCell",
    "DiagnosticRejectionCell",
    "PositiveDependenceCellResult",
    "PositiveDependenceDiagnosticRunner",
    "StatisticPathAudit",
    "audit_ar1_generator",
    "audit_statistic_paths",
)
