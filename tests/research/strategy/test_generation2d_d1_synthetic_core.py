from __future__ import annotations

from dataclasses import FrozenInstanceError
from decimal import Decimal
from pathlib import Path

import numpy as np
import pytest


def _module():
    from src.research.strategy import generation2d_d1_synthetic_core

    return generation2d_d1_synthetic_core


EXPECTED_IDS = (
    "G1_INDEPENDENT_BASELINE",
    "G2_AR1_RHO_PLUS_0.25",
    "G2_AR1_RHO_PLUS_0.50",
    "G2_AR1_RHO_PLUS_0.75",
    "G3_AR1_RHO_MINUS_0.25",
    "G3_AR1_RHO_MINUS_0.50",
    "G3_AR1_RHO_MINUS_0.75",
    "G4_ALTERNATING_VARIANCE_RATIO_2",
    "G4_ALTERNATING_VARIANCE_RATIO_4",
    "G5_GARCH11_PERSISTENCE_0.50",
    "G5_GARCH11_PERSISTENCE_0.75",
    "G5_GARCH11_PERSISTENCE_0.90",
    "G6_SHIFTED_EXPONENTIAL_POSITIVE_SKEW",
    "G6_SHIFTED_EXPONENTIAL_NEGATIVE_SKEW",
    "G7_STUDENT_T_DF_12",
    "G7_STUDENT_T_DF_8",
    "G7_STUDENT_T_DF_6",
    "G8_MA1_LRV_0.04_THETA_MINUS_0.80",
    "G8_MA1_LRV_0.01_THETA_MINUS_0.90",
    "G8_MA1_LRV_0_FAIL_CLOSED",
)


def test_manifest_is_exact_additive_union() -> None:
    module = _module()
    assert tuple(cell.cell_id for cell in module.GENERATION2D_D1_PRIMARY_CELLS) == EXPECTED_IDS
    assert len(module.GENERATION2D_D1_PRIMARY_CELLS) == 20
    assert tuple(cell.cell_id for cell in module.GENERATION2D_D1_ORDINARY_CELLS) == EXPECTED_IDS[:-1]
    assert module.GENERATION2D_D1_BOUNDARY_CELL.cell_id == EXPECTED_IDS[-1]
    with pytest.raises(FrozenInstanceError):
        module.GENERATION2D_D1_PRIMARY_CELLS[0].family = "G2"


def test_manifest_prohibits_unauthorized_cartesian_cells() -> None:
    module = _module()
    with pytest.raises(ValueError, match="canonical primary cell"):
        module.require_generation2d_d1_primary_cell("G2_AR1_PLUS_G7_T")


def test_seed_derivation_is_exact_and_domain_separated() -> None:
    module = _module()
    cell_id = EXPECTED_IDS[0]
    calibration = module.derive_generation2d_d1_cell_seed(
        namespace=module.GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE,
        cell_id=cell_id,
    )
    validation = module.derive_generation2d_d1_cell_seed(
        namespace=module.GENERATION2D_D1_VALIDATION_SEED_NAMESPACE,
        cell_id=cell_id,
    )
    import hashlib

    expected = int.from_bytes(
        hashlib.sha256(
            f"{module.GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE}|1|{cell_id}".encode("utf-8")
        ).digest()[:16],
        "big",
        signed=False,
    )
    assert calibration == expected
    assert calibration != validation
    assert all(
        module.derive_generation2d_d1_cell_seed(
            namespace=module.GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE,
            cell_id=cell.cell_id,
        )
        != module.derive_generation2d_d1_cell_seed(
            namespace=module.GENERATION2D_D1_VALIDATION_SEED_NAMESPACE,
            cell_id=cell.cell_id,
        )
        for cell in module.GENERATION2D_D1_ORDINARY_CELLS
    )


def test_rng_is_per_cell_pcg64_without_global_state_leakage() -> None:
    module = _module()
    before = np.random.get_state()
    rng = module.generation2d_d1_cell_rng(
        namespace=module.GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE,
        cell_id=EXPECTED_IDS[0],
    )
    after = np.random.get_state()
    assert isinstance(rng.bit_generator, np.random.PCG64)
    assert before[0] == after[0]
    assert np.array_equal(before[1], after[1])
    assert before[2:] == after[2:]


@pytest.mark.parametrize("cell_id", EXPECTED_IDS[:-1])
def test_all_ordinary_generators_are_deterministic_finite_and_exact_horizon(cell_id: str) -> None:
    module = _module()
    first = module.generate_generation2d_d1_path(
        cell=module.require_generation2d_d1_primary_cell(cell_id),
        namespace=module.GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE,
    )
    second = module.generate_generation2d_d1_path(
        cell=module.require_generation2d_d1_primary_cell(cell_id),
        namespace=module.GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE,
    )
    assert first.shape == (36,)
    assert first.dtype == np.float64
    assert np.array_equal(first, second)
    assert np.isfinite(first).all()


def test_g8_exact_zero_is_required_fail_closed() -> None:
    module = _module()
    with pytest.raises(module.Generation2DD1FailClosed, match="exact-zero"):
        module.generate_generation2d_d1_path(
            cell=module.GENERATION2D_D1_BOUNDARY_CELL,
            namespace=module.GENERATION2D_D1_VALIDATION_SEED_NAMESPACE,
        )


def test_d1_statistic_uses_t36_bartlett_l3_and_fails_closed() -> None:
    module = _module()
    values = np.arange(36, dtype=np.float64)
    result = module.compute_generation2d_d1_statistic(values)
    centered = values - values.mean()
    variance = np.dot(centered, centered) / 36
    for lag in range(1, 4):
        gamma = np.dot(centered[lag:], centered[:-lag]) / 36
        variance += 2 * (1 - lag / 4) * gamma
    expected = values.mean() / np.sqrt(variance / 36)
    assert result == pytest.approx(expected, rel=0, abs=1e-14)
    for invalid in (
        np.ones(36, dtype=np.float64),
        np.concatenate((np.zeros(35), np.array([np.nan]))),
    ):
        with pytest.raises(module.Generation2DD1FailClosed):
            module.compute_generation2d_d1_statistic(invalid)


def test_no_variance_repair_symbols_exist() -> None:
    source = Path("src/research/strategy/generation2d_d1_synthetic_core.py").read_text()
    assert "epsilon" not in source.lower()
    assert "absolute" not in source.lower()
    assert "clip(" not in source


def test_ceiling_order_statistic_is_exact_and_rejects_failed_draws() -> None:
    module = _module()
    assert module.ceiling_empirical_order_statistic(
        (4.0, 1.0, 3.0, 2.0), confidence=Decimal("0.75")
    ) == 3.0
    with pytest.raises(module.Generation2DD1FailClosed):
        module.ceiling_empirical_order_statistic(
            (1.0, None, 2.0), confidence=Decimal("0.99")
        )


def test_small_fixture_streams_are_worker_order_independent() -> None:
    module = _module()
    cells = module.GENERATION2D_D1_ORDINARY_CELLS[:3]
    forward = {
        cell.cell_id: module.generate_generation2d_d1_statistics(
            cell=cell,
            namespace=module.GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE,
            replication_count=3,
        )
        for cell in cells
    }
    reverse = {
        cell.cell_id: module.generate_generation2d_d1_statistics(
            cell=cell,
            namespace=module.GENERATION2D_D1_CALIBRATION_SEED_NAMESPACE,
            replication_count=3,
        )
        for cell in reversed(cells)
    }
    assert forward == reverse


def test_exact_zero_small_fixture_reports_every_draw_fail_closed() -> None:
    module = _module()
    assert module.generate_generation2d_d1_statistics(
        cell=module.GENERATION2D_D1_BOUNDARY_CELL,
        namespace=module.GENERATION2D_D1_VALIDATION_SEED_NAMESPACE,
        replication_count=4,
    ) == (None, None, None, None)


def test_target_authority_remains_outside_core_surface() -> None:
    source = Path("src/research/strategy/generation2d_d1_synthetic_core.py").read_text()
    assert "P3_CALIBRATION_TARGET_VALUE" not in source
    assert 'Decimal("0.01")' not in source
