from __future__ import annotations

from dataclasses import replace

import pytest

from src.research.statistics.d37_validation.mandatory_design_manifest import (
    MANDATORY_DESIGNS,
    SENTINEL_DESIGN_IDS,
)
from src.research.statistics.d37_validation.sentinel_calibration import (
    DIAGNOSTIC_TAIL_LEVELS,
    LEVEL1_REPLICATION_COUNT,
    SentinelCalibrationRunner,
    classify_diagnostic_cell,
    conservative_rejection,
    materialize_sentinel_designs,
)


def test_level1_contract_is_frozen() -> None:
    assert LEVEL1_REPLICATION_COUNT == 1_000_000
    assert DIAGNOSTIC_TAIL_LEVELS == (
        0.05,
        0.01,
        0.005,
        0.001,
        0.05 / 100,
        0.05 / 200,
        0.05 / 374,
    )


def test_materialized_sentinels_are_exact_frozen_inventory() -> None:
    sentinels = materialize_sentinel_designs()

    assert tuple(item.design_id for item in sentinels) == SENTINEL_DESIGN_IDS
    assert len(sentinels) == 10
    assert all(item in MANDATORY_DESIGNS for item in sentinels)


def test_conservative_rejection_requires_upper_critical_endpoint() -> None:
    assert conservative_rejection(3.01, critical_lower=2.9, critical_upper=3.0)
    assert not conservative_rejection(2.95, critical_lower=2.9, critical_upper=3.0)
    assert not conservative_rejection(3.0, critical_lower=2.9, critical_upper=3.0)


def test_diagnostic_classification_is_three_way() -> None:
    assert classify_diagnostic_cell(lower=0.01, upper=0.02, nominal=0.05) == "CLEAR_PASS"
    assert classify_diagnostic_cell(lower=0.08, upper=0.09, nominal=0.05) == "CLEAR_FAIL"
    assert classify_diagnostic_cell(lower=0.07, upper=0.08, nominal=0.05) == "INCONCLUSIVE"


def test_runner_counts_every_replication_and_non_evaluable_path() -> None:
    result = SentinelCalibrationRunner(
        replication_count=2_000,
        shard_count=2,
        chunk_size=500,
    ).run_design(materialize_sentinel_designs()[0])

    assert result.replication_count == 2_000
    assert result.valid_count + result.non_evaluable_count == 2_000
    assert all(cell.valid_count == result.valid_count for cell in result.cells)


def test_runner_replays_deterministically() -> None:
    runner = SentinelCalibrationRunner(replication_count=2_000, shard_count=2, chunk_size=500)
    design = materialize_sentinel_designs()[0]

    assert runner.run_design(design) == runner.run_design(design)


def test_runner_is_shard_order_invariant() -> None:
    runner = SentinelCalibrationRunner(replication_count=2_000, shard_count=2, chunk_size=500)
    design = materialize_sentinel_designs()[0]

    forward = runner.run_design(design, shard_order=(0, 1))
    reverse = runner.run_design(design, shard_order=(1, 0))
    assert forward == reverse


@pytest.mark.parametrize("design", materialize_sentinel_designs())
def test_runner_is_chunk_size_invariant(design: object) -> None:
    compact = SentinelCalibrationRunner(
        replication_count=2_000,
        shard_count=2,
        chunk_size=200,
    ).run_design(design)
    wide = SentinelCalibrationRunner(
        replication_count=2_000,
        shard_count=2,
        chunk_size=500,
    ).run_design(design)

    assert compact == wide


def test_result_binds_design_identity() -> None:
    result = SentinelCalibrationRunner(
        replication_count=1_000,
        shard_count=1,
        chunk_size=500,
    ).run_design(materialize_sentinel_designs()[0])

    with pytest.raises(ValueError, match="design identity"):
        replace(result, design_identity="sha256:" + "0" * 64)


def test_runner_has_no_future_or_candidate_input_surface() -> None:
    runner = SentinelCalibrationRunner(replication_count=1_000, shard_count=1, chunk_size=500)

    with pytest.raises(TypeError):
        runner.run_design(
            materialize_sentinel_designs()[0],
            future_input="prohibited",
        )
