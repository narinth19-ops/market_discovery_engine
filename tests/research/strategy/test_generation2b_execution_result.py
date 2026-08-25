from __future__ import annotations

from dataclasses import FrozenInstanceError
from decimal import Decimal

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
        generation2b_execution_result,
    )

    return generation2b_execution_result


def _ledger_identities():
    return tuple(
        (
            strategy_id,
            "sha256:" + format(index + 1, "064x"),
        )
        for index, strategy_id in enumerate(STRATEGY_IDS)
    )


def _strategy_result(module, strategy_id):
    return module.Generation2BExecutionStrategyResult(
        strategy_hypothesis_id=strategy_id,
        trade_count=100,
        minimum_position_multiplier="0.1",
        maximum_position_multiplier="2",
        mean_position_multiplier="0.5",
        median_position_multiplier="0.4",
        minimum_atr_fraction="0.0005",
        maximum_atr_fraction="0.01",
        mean_atr_fraction="0.002",
        median_atr_fraction="0.0015",
        normalized_cumulative="10",
        normalized_mean="0.1",
        gross_sized_cumulative="0.010",
        gross_sized_mean="0.0001",
    )


def _reconciliation_result(module, strategy_id):
    return module.Generation2BExecutionReconciliationResult(
        strategy_hypothesis_id=strategy_id,
        classification="N1",
        reconciled=True,
    )


def _result(module, **changes):
    values = {
        "result_version": 1,
        "execution_manifest_identity": SHA_A,
        "phase2b_batch_result_identity": SHA_B,
        "ledger_identities": _ledger_identities(),
        "target_risk_fraction": "0.001",
        "strategy_results": tuple(
            _strategy_result(module, strategy_id)
            for strategy_id in STRATEGY_IDS
        ),
        "reconciliation_results": tuple(
            _reconciliation_result(module, strategy_id)
            for strategy_id in STRATEGY_IDS
        ),
    }
    values.update(changes)
    return module.Generation2BExecutionArtifactResult(**values)


def test_generation2b_execution_result_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2BExecutionStrategyResult",
    )
    assert hasattr(
        module,
        "Generation2BExecutionReconciliationResult",
    )
    assert hasattr(
        module,
        "Generation2BExecutionArtifactResult",
    )
    assert hasattr(
        module,
        "compute_generation2b_execution_result_identity",
    )


def test_result_version_is_frozen() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(module, result_version=2)


@pytest.mark.parametrize(
    "field",
    [
        "execution_manifest_identity",
        "phase2b_batch_result_identity",
    ],
)
def test_top_level_authority_fields_require_sha256(
    field: str,
) -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(module, **{field: "not-sha256"})


def test_ledger_identities_require_exact_frozen_family() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(
            module,
            ledger_identities=_ledger_identities()[:-1],
        )


def test_ledger_identities_reject_wrong_order() -> None:
    module = _module()

    reversed_identities = tuple(
        reversed(_ledger_identities())
    )

    with pytest.raises(ValueError):
        _result(
            module,
            ledger_identities=reversed_identities,
        )


def test_ledger_identity_values_require_sha256() -> None:
    module = _module()

    identities = list(_ledger_identities())
    identities[0] = (
        identities[0][0],
        "bad",
    )

    with pytest.raises(ValueError):
        _result(
            module,
            ledger_identities=tuple(identities),
        )


def test_target_risk_fraction_is_frozen() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(
            module,
            target_risk_fraction="0.002",
        )


def test_strategy_results_require_exact_frozen_family() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(
            module,
            strategy_results=tuple(
                _strategy_result(module, strategy_id)
                for strategy_id in STRATEGY_IDS[:-1]
            ),
        )


def test_reconciliation_results_require_exact_frozen_family() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(
            module,
            reconciliation_results=tuple(
                _reconciliation_result(
                    module,
                    strategy_id,
                )
                for strategy_id in STRATEGY_IDS[:-1]
            ),
        )


def test_reconciliation_must_pass_for_every_strategy() -> None:
    module = _module()

    items = list(
        _result(module).reconciliation_results
    )

    items[0] = module.Generation2BExecutionReconciliationResult(
        strategy_hypothesis_id=(
            items[0].strategy_hypothesis_id
        ),
        classification=items[0].classification,
        reconciled=False,
    )

    with pytest.raises(ValueError):
        _result(
            module,
            reconciliation_results=tuple(items),
        )


def test_classification_is_frozen_to_allowed_family() -> None:
    module = _module()

    with pytest.raises(ValueError):
        module.Generation2BExecutionReconciliationResult(
            strategy_hypothesis_id=STRATEGY_IDS[0],
            classification="UNKNOWN",
            reconciled=True,
        )


def test_decimal_fields_must_be_finite_decimal_strings() -> None:
    module = _module()

    with pytest.raises(ValueError):
        module.Generation2BExecutionStrategyResult(
            strategy_hypothesis_id=STRATEGY_IDS[0],
            trade_count=100,
            minimum_position_multiplier="NaN",
            maximum_position_multiplier="2",
            mean_position_multiplier="0.5",
            median_position_multiplier="0.4",
            minimum_atr_fraction="0.0005",
            maximum_atr_fraction="0.01",
            mean_atr_fraction="0.002",
            median_atr_fraction="0.0015",
            normalized_cumulative="10",
            normalized_mean="0.1",
            gross_sized_cumulative="0.010",
            gross_sized_mean="0.0001",
        )


def test_trade_count_must_be_positive() -> None:
    module = _module()

    with pytest.raises(ValueError):
        module.Generation2BExecutionStrategyResult(
            strategy_hypothesis_id=STRATEGY_IDS[0],
            trade_count=0,
            minimum_position_multiplier="0.1",
            maximum_position_multiplier="2",
            mean_position_multiplier="0.5",
            median_position_multiplier="0.4",
            minimum_atr_fraction="0.0005",
            maximum_atr_fraction="0.01",
            mean_atr_fraction="0.002",
            median_atr_fraction="0.0015",
            normalized_cumulative="10",
            normalized_mean="0.1",
            gross_sized_cumulative="0.010",
            gross_sized_mean="0.0001",
        )


def test_execution_result_identity_is_deterministic() -> None:
    module = _module()

    first = (
        module.compute_generation2b_execution_result_identity(
            _result(module)
        )
    )
    second = (
        module.compute_generation2b_execution_result_identity(
            _result(module)
        )
    )

    assert first == second
    assert first.startswith("sha256:")
    assert len(first) == 71


def test_execution_result_identity_changes_with_semantic_change() -> None:
    module = _module()

    original = _result(module)

    changed_results = list(original.strategy_results)

    first = changed_results[0]

    changed_results[0] = (
        module.Generation2BExecutionStrategyResult(
            **{
                **first.__dict__,
                "gross_sized_mean": "0.0002",
            }
        )
    )

    before = (
        module.compute_generation2b_execution_result_identity(
            original
        )
    )

    after = (
        module.compute_generation2b_execution_result_identity(
            _result(
                module,
                strategy_results=tuple(
                    changed_results
                ),
            )
        )
    )

    assert before != after


def test_execution_result_identity_binds_ledger_authority() -> None:
    module = _module()

    before = (
        module.compute_generation2b_execution_result_identity(
            _result(module)
        )
    )

    identities = list(_ledger_identities())
    identities[0] = (
        identities[0][0],
        "sha256:" + "f" * 64,
    )

    after = (
        module.compute_generation2b_execution_result_identity(
            _result(
                module,
                ledger_identities=tuple(identities),
            )
        )
    )

    assert before != after


def test_execution_result_identity_binds_phase2b_batch() -> None:
    module = _module()

    first = (
        module.compute_generation2b_execution_result_identity(
            _result(module)
        )
    )

    second = (
        module.compute_generation2b_execution_result_identity(
            _result(
                module,
                phase2b_batch_result_identity=(
                    "sha256:" + "c" * 64
                ),
            )
        )
    )

    assert first != second


def test_execution_result_is_immutable() -> None:
    module = _module()

    result = _result(module)

    with pytest.raises(
        (FrozenInstanceError, AttributeError),
    ):
        result.result_version = 2
