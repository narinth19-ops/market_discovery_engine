from __future__ import annotations

import pytest

from src.research.statistics.d37_validation.positive_dependence_diagnostic import (
    ROOT_CAUSE_REPLICATION_COUNT,
    ROOT_CAUSE_RHO_GRID,
    ROOT_CAUSE_T_GRID,
    ROOT_CAUSE_TAILS,
    PositiveDependenceDiagnosticRunner,
    audit_ar1_generator,
    audit_statistic_paths,
)


def test_root_cause_grid_contract_is_frozen() -> None:
    assert ROOT_CAUSE_REPLICATION_COUNT == 250_000
    assert ROOT_CAUSE_RHO_GRID == (0.0, 0.25, 0.50, 0.70)
    assert ROOT_CAUSE_T_GRID == (36, 72, 144, 288, 576)
    assert ROOT_CAUSE_TAILS == (0.05, 0.01, 0.001, 0.05 / 374)


@pytest.mark.parametrize("rho", ROOT_CAUSE_RHO_GRID)
def test_grid_runner_is_chunk_invariant(rho: float) -> None:
    compact = PositiveDependenceDiagnosticRunner(
        replication_count=2_000,
        shard_count=2,
        chunk_size=200,
    ).run_cell(rho=rho, lattice_length=72, support="FULL")
    wide = PositiveDependenceDiagnosticRunner(
        replication_count=2_000,
        shard_count=2,
        chunk_size=500,
    ).run_cell(rho=rho, lattice_length=72, support="FULL")

    assert compact == wide


def test_generator_audit_checks_stationary_ar1_facts() -> None:
    audit = audit_ar1_generator(
        rho=0.7,
        lattice_length=36,
        replication_count=20_000,
        chunk_size=1_000,
    )

    assert audit.replication_count == 20_000
    assert len(audit.empirical_autocorrelations) == 10
    assert audit.target_autocorrelations == pytest.approx(
        tuple(0.7**lag for lag in range(1, 11))
    )
    assert abs(audit.empirical_mean) < 0.02
    assert abs(audit.empirical_variance - 1.0) < 0.03


@pytest.mark.parametrize("support", ("FULL", "REGULAR_24_OF_36"))
def test_statistic_audit_matches_independent_scalar_reference(support: str) -> None:
    audit = audit_statistic_paths(
        rho=0.7,
        lattice_length=36,
        path_count=256,
        support=support,
    )

    assert audit.path_count == 256
    assert audit.non_evaluable_count == 0
    assert audit.maximum_score_mean_error <= 1e-12
    assert audit.maximum_cumulative_error <= 1e-12
    assert audit.maximum_normalizer_error <= 1e-12
    assert audit.maximum_statistic_error <= 1e-12


def test_grid_runner_has_no_future_input_surface() -> None:
    runner = PositiveDependenceDiagnosticRunner(
        replication_count=1_000,
        shard_count=1,
        chunk_size=500,
    )

    with pytest.raises(TypeError):
        runner.run_cell(
            rho=0.7,
            lattice_length=36,
            support="FULL",
            future_input="prohibited",
        )
