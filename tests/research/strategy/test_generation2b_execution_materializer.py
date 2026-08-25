from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import pytest


SHA_A = "sha256:" + "a" * 64
SHA_B = "sha256:" + "b" * 64

STRATEGY_IDS = (
    "STRAT_G1_0001_V1",
    "STRAT_G1_0013_V1",
    "STRAT_G1_0002_V1",
    "STRAT_G1_0016_V1",
    "STRAT_G1_0019_V1",
    "STRAT_G1_0024_V1",
    "STRAT_G1_0027_V1",
    "STRAT_G1_0023_V1",
    "STRAT_G1_0022_V1",
)


def _module():
    from src.research.strategy import (
        generation2b_execution_materializer,
    )

    return generation2b_execution_materializer


@dataclass(frozen=True)
class _StrategyResult:
    strategy_hypothesis_id: str
    trade_count: int = 100
    minimum_position_multiplier: Decimal = Decimal("0.1")
    maximum_position_multiplier: Decimal = Decimal("2")
    mean_position_multiplier: Decimal = Decimal("0.5")
    median_position_multiplier: Decimal = Decimal("0.4")
    minimum_atr_fraction: Decimal = Decimal("0.0005")
    maximum_atr_fraction: Decimal = Decimal("0.01")
    mean_atr_fraction: Decimal = Decimal("0.002")
    median_atr_fraction: Decimal = Decimal("0.0015")
    normalized_cumulative: Decimal = Decimal("10")
    normalized_mean: Decimal = Decimal("0.1")
    gross_sized_cumulative: Decimal = Decimal("0.010")
    gross_sized_mean: Decimal = Decimal("0.0001")


@dataclass(frozen=True)
class _BatchResult:
    target_risk_fraction: Decimal
    results: tuple[_StrategyResult, ...]


@dataclass(frozen=True)
class _ReconciliationResult:
    strategy_hypothesis_id: str
    classification: str
    reconciled: bool


def _execution_result():
    from src.research.strategy.generation2b_execution_runner import (
        Generation2BExecutionResult,
    )

    return Generation2BExecutionResult(
        execution_manifest_identity=SHA_A,
        batch_result=_BatchResult(
            target_risk_fraction=Decimal("0.001"),
            results=tuple(
                _StrategyResult(strategy_id)
                for strategy_id in STRATEGY_IDS
            ),
        ),
        reconciliation_results=tuple(
            _ReconciliationResult(
                strategy_hypothesis_id=strategy_id,
                classification="N1",
                reconciled=True,
            )
            for strategy_id in STRATEGY_IDS
        ),
    )


def _ledger_identities():
    return tuple(
        (
            strategy_id,
            "sha256:" + format(index + 1, "064x"),
        )
        for index, strategy_id in enumerate(STRATEGY_IDS)
    )


def test_materializer_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "materialize_generation2b_execution_result",
    )


def test_materializer_requires_execution_result() -> None:
    module = _module()

    with pytest.raises(TypeError):
        module.materialize_generation2b_execution_result(
            execution_result=object(),
            phase2b_batch_result_identity=SHA_B,
            ledger_identities=_ledger_identities(),
        )


def test_materializer_requires_phase2b_batch_sha256() -> None:
    module = _module()

    with pytest.raises(ValueError):
        module.materialize_generation2b_execution_result(
            execution_result=_execution_result(),
            phase2b_batch_result_identity="bad",
            ledger_identities=_ledger_identities(),
        )


def test_materializer_requires_complete_ledger_family() -> None:
    module = _module()

    with pytest.raises(ValueError):
        module.materialize_generation2b_execution_result(
            execution_result=_execution_result(),
            phase2b_batch_result_identity=SHA_B,
            ledger_identities=_ledger_identities()[:-1],
        )


def test_materializer_preserves_strategy_family_order() -> None:
    module = _module()

    artifact = module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )

    assert tuple(
        item.strategy_hypothesis_id
        for item in artifact.strategy_results
    ) == STRATEGY_IDS


def test_materializer_preserves_reconciliation_family_order() -> None:
    module = _module()

    artifact = module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )

    assert tuple(
        item.strategy_hypothesis_id
        for item in artifact.reconciliation_results
    ) == STRATEGY_IDS


def test_materializer_preserves_execution_manifest_identity() -> None:
    module = _module()

    artifact = module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )

    assert artifact.execution_manifest_identity == SHA_A


def test_materializer_preserves_phase2b_batch_identity() -> None:
    module = _module()

    artifact = module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )

    assert artifact.phase2b_batch_result_identity == SHA_B


def test_materializer_preserves_ledger_identities() -> None:
    module = _module()

    artifact = module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )

    assert artifact.ledger_identities == _ledger_identities()


def test_materializer_preserves_target_risk_fraction() -> None:
    module = _module()

    artifact = module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )

    assert artifact.target_risk_fraction == "0.001"


def test_materializer_decimalizes_strategy_results_canonically() -> None:
    module = _module()

    artifact = module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )

    first = artifact.strategy_results[0]

    assert first.minimum_position_multiplier == "0.1"
    assert first.maximum_position_multiplier == "2"
    assert first.normalized_cumulative == "10"
    assert first.gross_sized_cumulative == "0.010"


def test_materializer_preserves_reconciliation_results() -> None:
    module = _module()

    artifact = module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )

    assert all(
        item.reconciled
        for item in artifact.reconciliation_results
    )

    assert all(
        item.classification == "N1"
        for item in artifact.reconciliation_results
    )


def test_materialized_result_has_semantic_identity() -> None:
    module = _module()

    artifact = module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )

    identity = (
        module.compute_generation2b_execution_result_identity(
            artifact
        )
    )

    assert identity.startswith("sha256:")
    assert len(identity) == 71


def test_materialization_is_deterministic() -> None:
    module = _module()

    first = module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )

    second = module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )

    assert first == second

    assert (
        module.compute_generation2b_execution_result_identity(first)
        ==
        module.compute_generation2b_execution_result_identity(second)
    )


def test_materializer_does_not_write_files(
    tmp_path: Path,
    monkeypatch,
) -> None:
    module = _module()

    def forbidden_write(*args, **kwargs):
        raise AssertionError(
            "pure materializer must not write filesystem"
        )

    monkeypatch.setattr(
        Path,
        "write_text",
        forbidden_write,
    )
    monkeypatch.setattr(
        Path,
        "write_bytes",
        forbidden_write,
    )

    module.materialize_generation2b_execution_result(
        execution_result=_execution_result(),
        phase2b_batch_result_identity=SHA_B,
        ledger_identities=_ledger_identities(),
    )
