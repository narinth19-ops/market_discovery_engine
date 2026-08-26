"""Target-independent Generation-2D D1 synthetic primitives."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING
from hashlib import sha256
import math

import numpy as np


GENERATION2D_D1_HORIZON = 36
GENERATION2D_D1_BANDWIDTH = 3
GENERATION2D_D1_MASTER_SEED = 1
GENERATION2D_D1_VALIDATION_SEED_NAMESPACE = (
    "MDE_GENERATION_2D_D1_SYNTHETIC_CELL_SEED_V1"
)
GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE = (
    "MDE_GENERATION_2D_D1_CRITICAL_VALUE_CALIBRATION_CELL_SEED_V1"
)
GENERATION2D_D1_CONFIDENCE_LEVEL = Decimal("0.99")
GENERATION2D_D1_CALIBRATION_REPLICATION_COUNT = 100_000
GENERATION2D_D1_CALIBRATION_RANK = 99_000
GENERATION2D_D1_CALIBRATION_INDEX = 98_999


class Generation2DD1FailClosed(ValueError):
    """A required D1 statistic cannot be issued."""


@dataclass(frozen=True)
class Generation2DD1SyntheticCell:
    cell_id: str
    family: str
    parameters: tuple[tuple[str, float], ...] = ()
    required_fail_closed: bool = False


def _cell(
    cell_id: str,
    family: str,
    **parameters: float,
) -> Generation2DD1SyntheticCell:
    return Generation2DD1SyntheticCell(
        cell_id=cell_id,
        family=family,
        parameters=tuple(parameters.items()),
    )


GENERATION2D_D1_PRIMARY_CELLS = (
    _cell("G1_INDEPENDENT_BASELINE", "G1"),
    _cell("G2_AR1_RHO_PLUS_0.25", "G2", rho=0.25),
    _cell("G2_AR1_RHO_PLUS_0.50", "G2", rho=0.50),
    _cell("G2_AR1_RHO_PLUS_0.75", "G2", rho=0.75),
    _cell("G3_AR1_RHO_MINUS_0.25", "G3", rho=-0.25),
    _cell("G3_AR1_RHO_MINUS_0.50", "G3", rho=-0.50),
    _cell("G3_AR1_RHO_MINUS_0.75", "G3", rho=-0.75),
    _cell("G4_ALTERNATING_VARIANCE_RATIO_2", "G4", ratio=2.0),
    _cell("G4_ALTERNATING_VARIANCE_RATIO_4", "G4", ratio=4.0),
    _cell("G5_GARCH11_PERSISTENCE_0.50", "G5", persistence=0.50),
    _cell("G5_GARCH11_PERSISTENCE_0.75", "G5", persistence=0.75),
    _cell("G5_GARCH11_PERSISTENCE_0.90", "G5", persistence=0.90),
    _cell("G6_SHIFTED_EXPONENTIAL_POSITIVE_SKEW", "G6", sign=1.0),
    _cell("G6_SHIFTED_EXPONENTIAL_NEGATIVE_SKEW", "G6", sign=-1.0),
    _cell("G7_STUDENT_T_DF_12", "G7", df=12.0),
    _cell("G7_STUDENT_T_DF_8", "G7", df=8.0),
    _cell("G7_STUDENT_T_DF_6", "G7", df=6.0),
    _cell("G8_MA1_LRV_0.04_THETA_MINUS_0.80", "G8", theta=-0.80),
    _cell("G8_MA1_LRV_0.01_THETA_MINUS_0.90", "G8", theta=-0.90),
    Generation2DD1SyntheticCell(
        cell_id="G8_MA1_LRV_0_FAIL_CLOSED",
        family="G8",
        parameters=(("theta", -1.0),),
        required_fail_closed=True,
    ),
)
GENERATION2D_D1_ORDINARY_CELLS = GENERATION2D_D1_PRIMARY_CELLS[:-1]
GENERATION2D_D1_BOUNDARY_CELL = GENERATION2D_D1_PRIMARY_CELLS[-1]
_CELL_BY_ID = {cell.cell_id: cell for cell in GENERATION2D_D1_PRIMARY_CELLS}


def require_generation2d_d1_primary_cell(
    cell_id: str,
) -> Generation2DD1SyntheticCell:
    if not isinstance(cell_id, str):
        raise TypeError("cell_id must be str")
    try:
        return _CELL_BY_ID[cell_id]
    except KeyError as exc:
        raise ValueError("cell_id is not a canonical primary cell") from exc


def derive_generation2d_d1_cell_seed(*, namespace: str, cell_id: str) -> int:
    if namespace not in {
        GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE,
        GENERATION2D_D1_VALIDATION_SEED_NAMESPACE,
    }:
        raise ValueError("unauthorized seed namespace")
    require_generation2d_d1_primary_cell(cell_id)
    canonical = f"{namespace}|{GENERATION2D_D1_MASTER_SEED}|{cell_id}".encode(
        "utf-8"
    )
    return int.from_bytes(sha256(canonical).digest()[:16], "big", signed=False)


def generation2d_d1_cell_rng(*, namespace: str, cell_id: str) -> np.random.Generator:
    seed = derive_generation2d_d1_cell_seed(
        namespace=namespace,
        cell_id=cell_id,
    )
    return np.random.Generator(np.random.PCG64(seed))


def _parameter(cell: Generation2DD1SyntheticCell, name: str) -> float:
    return dict(cell.parameters)[name]


def _generate_with_rng(
    cell: Generation2DD1SyntheticCell,
    rng: np.random.Generator,
) -> np.ndarray:
    if cell.required_fail_closed:
        raise Generation2DD1FailClosed("G8 exact-zero LRV must fail closed")
    size = GENERATION2D_D1_HORIZON
    if cell.family == "G1":
        values = rng.standard_normal(size)
    elif cell.family in {"G2", "G3"}:
        rho = _parameter(cell, "rho")
        values = np.empty(size, dtype=np.float64)
        values[0] = rng.standard_normal()
        shocks = rng.standard_normal(size - 1) * math.sqrt(1.0 - rho * rho)
        for index in range(1, size):
            values[index] = rho * values[index - 1] + shocks[index - 1]
    elif cell.family == "G4":
        ratio = _parameter(cell, "ratio")
        low = 2.0 / (1.0 + ratio)
        high = 2.0 * ratio / (1.0 + ratio)
        variances = np.tile((low, high), size // 2)
        values = rng.standard_normal(size) * np.sqrt(variances)
    elif cell.family == "G5":
        persistence = _parameter(cell, "persistence")
        alpha = 0.10 * persistence
        beta = 0.90 * persistence
        omega = 1.0 - persistence
        shocks = rng.standard_normal(size)
        values = np.empty(size, dtype=np.float64)
        conditional_variance = 1.0
        for index in range(size):
            values[index] = math.sqrt(conditional_variance) * shocks[index]
            conditional_variance = (
                omega
                + alpha * values[index] * values[index]
                + beta * conditional_variance
            )
    elif cell.family == "G6":
        values = _parameter(cell, "sign") * (rng.exponential(1.0, size) - 1.0)
    elif cell.family == "G7":
        df = _parameter(cell, "df")
        values = rng.standard_t(df, size) * math.sqrt((df - 2.0) / df)
    elif cell.family == "G8":
        theta = _parameter(cell, "theta")
        shocks = rng.standard_normal(size + 1)
        values = shocks[1:] + theta * shocks[:-1]
    else:
        raise ValueError("unauthorized generator family")
    result = np.asarray(values, dtype=np.float64)
    if result.shape != (size,) or not np.isfinite(result).all():
        raise Generation2DD1FailClosed("generator produced invalid path")
    return result


def generate_generation2d_d1_path(
    *,
    cell: Generation2DD1SyntheticCell,
    namespace: str,
) -> np.ndarray:
    if type(cell) is not Generation2DD1SyntheticCell:
        raise TypeError("cell has wrong type")
    canonical = require_generation2d_d1_primary_cell(cell.cell_id)
    if cell != canonical:
        raise ValueError("cell does not match canonical primary cell")
    return _generate_with_rng(
        cell,
        generation2d_d1_cell_rng(namespace=namespace, cell_id=cell.cell_id),
    )


def compute_generation2d_d1_statistic(values: np.ndarray) -> float:
    array = np.asarray(values)
    if array.dtype != np.float64 or array.shape != (GENERATION2D_D1_HORIZON,):
        raise ValueError("D1 requires exact float64 T=36 path")
    if not np.isfinite(array).all():
        raise Generation2DD1FailClosed("nonfinite D1 input")
    mean = float(np.sum(array, dtype=np.float64) / GENERATION2D_D1_HORIZON)
    centered = array - mean
    variance = float(
        np.sum(centered * centered, dtype=np.float64)
        / GENERATION2D_D1_HORIZON
    )
    for lag in range(1, GENERATION2D_D1_BANDWIDTH + 1):
        covariance = float(
            np.sum(centered[lag:] * centered[:-lag], dtype=np.float64)
            / GENERATION2D_D1_HORIZON
        )
        weight = 1.0 - lag / (GENERATION2D_D1_BANDWIDTH + 1.0)
        variance += 2.0 * weight * covariance
    if not math.isfinite(variance) or variance <= 0.0:
        raise Generation2DD1FailClosed("nonpositive or nonfinite long-run variance")
    standard_error = math.sqrt(variance / GENERATION2D_D1_HORIZON)
    statistic = mean / standard_error
    if not math.isfinite(statistic):
        raise Generation2DD1FailClosed("nonfinite D1 statistic")
    return statistic


def generate_generation2d_d1_statistics(
    *,
    cell: Generation2DD1SyntheticCell,
    namespace: str,
    replication_count: int,
) -> tuple[float | None, ...]:
    if type(cell) is not Generation2DD1SyntheticCell:
        raise TypeError("cell has wrong type")
    if cell != require_generation2d_d1_primary_cell(cell.cell_id):
        raise ValueError("cell does not match canonical primary cell")
    if not isinstance(replication_count, int) or replication_count <= 0:
        raise ValueError("replication_count must be positive int")
    if cell.required_fail_closed:
        return (None,) * replication_count
    rng = generation2d_d1_cell_rng(namespace=namespace, cell_id=cell.cell_id)
    return tuple(
        compute_generation2d_d1_statistic(_generate_with_rng(cell, rng))
        for _ in range(replication_count)
    )


def ceiling_empirical_order_statistic(
    statistics: tuple[float | None, ...],
    *,
    confidence: Decimal,
) -> float:
    if not isinstance(statistics, tuple) or not statistics:
        raise ValueError("statistics must be non-empty tuple")
    if not isinstance(confidence, Decimal) or not Decimal("0") < confidence <= Decimal("1"):
        raise ValueError("confidence outside valid domain")
    if any(value is None or not math.isfinite(value) for value in statistics):
        raise Generation2DD1FailClosed("failed or nonfinite calibration draw")
    rank = int(
        (Decimal(len(statistics)) * confidence).to_integral_value(
            rounding=ROUND_CEILING
        )
    )
    if not 1 <= rank <= len(statistics):
        raise Generation2DD1FailClosed("invalid empirical rank")
    return sorted(float(value) for value in statistics)[rank - 1]
