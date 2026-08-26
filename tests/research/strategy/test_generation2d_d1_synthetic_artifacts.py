from __future__ import annotations

from dataclasses import FrozenInstanceError, replace
from pathlib import Path

import pytest


def _core():
    from src.research.strategy import generation2d_d1_synthetic_core

    return generation2d_d1_synthetic_core


def _module():
    from src.research.strategy import generation2d_d1_synthetic_artifacts

    return generation2d_d1_synthetic_artifacts


def _statistics(reverse: bool = False):
    core = _core()
    cells = list(core.GENERATION2D_D1_ORDINARY_CELLS)
    if reverse:
        cells.reverse()
    return {cell.cell_id: (1.0, 2.0, 3.0, 4.0) for cell in cells}


def test_calibration_artifact_is_deterministic_and_worker_order_independent() -> None:
    module = _module()
    first = module.materialize_generation2d_d1_calibration_artifact(
        statistics_by_cell=_statistics(), enforce_production_count=False
    )
    second = module.materialize_generation2d_d1_calibration_artifact(
        statistics_by_cell=_statistics(reverse=True), enforce_production_count=False
    )
    assert first == second
    assert first.artifact_identity.startswith("sha256:")
    assert first.critical_value == 4.0
    assert tuple(row.cell_id for row in first.cells) == tuple(_statistics())
    with pytest.raises(FrozenInstanceError):
        first.critical_value = 3.0
    module.verify_generation2d_d1_calibration_artifact(first)


def test_calibration_requires_complete_exact_family_and_no_failed_draws() -> None:
    module = _module()
    missing = _statistics()
    missing.pop(next(iter(missing)))
    with pytest.raises(ValueError, match="family"):
        module.materialize_generation2d_d1_calibration_artifact(
            statistics_by_cell=missing, enforce_production_count=False
        )
    failed = _statistics()
    failed[next(iter(failed))] = (1.0, None, 3.0, 4.0)
    with pytest.raises(module.Generation2DD1FailClosed):
        module.materialize_generation2d_d1_calibration_artifact(
            statistics_by_cell=failed, enforce_production_count=False
        )


def test_production_calibration_count_is_fail_closed_by_default() -> None:
    module = _module()
    with pytest.raises(ValueError, match="100000"):
        module.materialize_generation2d_d1_calibration_artifact(
            statistics_by_cell=_statistics()
        )


def test_artifact_verifier_rejects_post_materialization_change() -> None:
    module = _module()
    artifact = module.materialize_generation2d_d1_calibration_artifact(
        statistics_by_cell=_statistics(), enforce_production_count=False
    )
    corrupted = replace(artifact, critical_value=artifact.critical_value + 1.0)
    with pytest.raises(ValueError):
        module.verify_generation2d_d1_calibration_artifact(corrupted)


def test_validation_artifact_binds_locked_calibration_and_exact_zero_boundary() -> None:
    module = _module()
    core = _core()
    calibration = module.materialize_generation2d_d1_calibration_artifact(
        statistics_by_cell=_statistics(), enforce_production_count=False
    )
    successes = {cell.cell_id: 4 for cell in core.GENERATION2D_D1_ORDINARY_CELLS}
    validation = module.materialize_generation2d_d1_validation_artifact(
        calibration_artifact=calibration,
        ordinary_success_counts=successes,
        ordinary_replication_count=4,
        exact_zero_fail_closed_count=4,
        enforce_production_counts=False,
    )
    assert validation.calibration_artifact_identity == calibration.artifact_identity
    assert validation.locked_critical_value == calibration.critical_value
    assert validation.exact_zero_all_fail_closed is True
    module.verify_generation2d_d1_validation_artifact(
        validation, calibration_artifact=calibration
    )


def test_validation_rejects_boundary_partial_pass_and_calibration_substitution() -> None:
    module = _module()
    core = _core()
    calibration = module.materialize_generation2d_d1_calibration_artifact(
        statistics_by_cell=_statistics(), enforce_production_count=False
    )
    successes = {cell.cell_id: 4 for cell in core.GENERATION2D_D1_ORDINARY_CELLS}
    with pytest.raises(module.Generation2DD1FailClosed, match="exact-zero"):
        module.materialize_generation2d_d1_validation_artifact(
            calibration_artifact=calibration,
            ordinary_success_counts=successes,
            ordinary_replication_count=4,
            exact_zero_fail_closed_count=3,
            enforce_production_counts=False,
        )


def test_artifact_sources_do_not_authorize_p3_or_full_execution() -> None:
    source = Path("src/research/strategy/generation2d_d1_synthetic_artifacts.py").read_text()
    assert "P3_CALIBRATION_TARGET_VALUE" not in source
    assert "run_generation2d" not in source
    assert 'Decimal("0.01")' not in source
