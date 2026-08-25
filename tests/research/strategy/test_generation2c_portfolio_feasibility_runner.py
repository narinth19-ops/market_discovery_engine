from __future__ import annotations

from dataclasses import FrozenInstanceError
from decimal import Decimal
from pathlib import Path

import pytest

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    GENERATION2C_STRATEGY_IDS,
    ExposureTrade,
)
from src.research.strategy.generation2c_portfolio_feasibility_result import (
    GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY,
    GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY,
)


def _module():
    from src.research.strategy import (
        generation2c_portfolio_feasibility_runner,
    )

    return generation2c_portfolio_feasibility_runner


def _trade(
    strategy_id: str,
    *,
    minute_offset: int = 0,
) -> ExposureTrade:
    from datetime import datetime, timedelta

    entry = datetime(2025, 1, 1, 10, 0) + timedelta(
        minutes=minute_offset
    )

    return ExposureTrade(
        strategy_id=strategy_id,
        signal_timestamp=entry - timedelta(minutes=1),
        entry_timestamp=entry,
        exit_timestamp=entry,
        position_multiplier=Decimal("1"),
    )


def _trades() -> tuple[ExposureTrade, ...]:
    return tuple(
        _trade(
            strategy_id,
            minute_offset=index,
        )
        for index, strategy_id in enumerate(
            GENERATION2C_STRATEGY_IDS
        )
    )


def _run(module, *, trades=None, **changes):
    values = {
        "generation2b_semantic_identity": (
            GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
        ),
        "generation2b_artifact_identity": (
            GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
        ),
        "target_risk_fraction": "0.001",
        "strategy_hypothesis_ids": GENERATION2C_STRATEGY_IDS,
        "trades": _trades() if trades is None else trades,
    }
    values.update(changes)

    return module.run_generation2c_portfolio_feasibility(
        **values
    )


def test_runner_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2CPortfolioFeasibilityRunnerResult",
    )
    assert hasattr(
        module,
        "run_generation2c_portfolio_feasibility",
    )


def test_runner_result_is_immutable() -> None:
    module = _module()

    result = _run(module)

    with pytest.raises(
        (FrozenInstanceError, AttributeError),
    ):
        result.semantic_result_identity = "changed"


def test_runner_exposes_canonical_result_and_semantic_identity() -> None:
    module = _module()

    result = _run(module)

    assert result.canonical_result is not None
    assert result.semantic_result_identity.startswith("sha256:")
    assert len(result.semantic_result_identity) == 71


@pytest.mark.parametrize(
    "field,value",
    [
        (
            "generation2b_semantic_identity",
            "sha256:" + "a" * 64,
        ),
        (
            "generation2b_artifact_identity",
            "sha256:" + "b" * 64,
        ),
        (
            "target_risk_fraction",
            "0.002",
        ),
    ],
)
def test_runner_rejects_wrong_upstream_authority(
    field: str,
    value: str,
) -> None:
    module = _module()

    with pytest.raises(ValueError):
        _run(
            module,
            **{field: value},
        )


def test_runner_requires_exact_strategy_family_and_order() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _run(
            module,
            strategy_hypothesis_ids=(
                GENERATION2C_STRATEGY_IDS[:-1]
            ),
        )

    with pytest.raises(ValueError):
        _run(
            module,
            strategy_hypothesis_ids=tuple(
                reversed(GENERATION2C_STRATEGY_IDS)
            ),
        )


def test_runner_is_independent_of_trade_input_order() -> None:
    module = _module()

    trades = _trades()

    first = _run(
        module,
        trades=trades,
    )
    second = _run(
        module,
        trades=tuple(reversed(trades)),
    )

    assert first.canonical_result == second.canonical_result
    assert (
        first.semantic_result_identity
        == second.semantic_result_identity
    )


def test_runner_builds_complete_pairwise_family() -> None:
    module = _module()

    result = _run(module)

    assert len(
        result.canonical_result.pairwise_overlap
    ) == 36


def test_runner_preserves_exact_strategy_family() -> None:
    module = _module()

    result = _run(module)

    assert (
        result.canonical_result.strategy_hypothesis_ids
        == GENERATION2C_STRATEGY_IDS
    )


def test_runner_uses_frozen_upstream_authority() -> None:
    module = _module()

    result = _run(module)

    assert (
        result.canonical_result.generation2b_semantic_identity
        == GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
    )
    assert (
        result.canonical_result.generation2b_artifact_identity
        == GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
    )
    assert result.canonical_result.target_risk_fraction == "0.001"


def test_runner_has_no_filesystem_write_side_effect(
    monkeypatch,
) -> None:
    module = _module()

    def forbidden_write(*args, **kwargs):
        raise AssertionError(
            "Generation-2C runner must not write filesystem"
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

    _run(module)


def test_authority_failure_occurs_before_scientific_evaluation(
    monkeypatch,
) -> None:
    module = _module()

    called = []

    def forbidden(*args, **kwargs):
        called.append(True)
        raise AssertionError(
            "scientific evaluation occurred before authority gate"
        )

    monkeypatch.setattr(
        module,
        "aggregate_concurrent_exposure",
        forbidden,
        raising=False,
    )

    with pytest.raises(ValueError):
        _run(
            module,
            generation2b_artifact_identity=(
                "sha256:" + "f" * 64
            ),
        )

    assert called == []
