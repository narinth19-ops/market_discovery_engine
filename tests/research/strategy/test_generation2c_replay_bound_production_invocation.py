from __future__ import annotations

import inspect
from pathlib import Path

import pytest

from src.research.strategy import (
    generation2c_portfolio_feasibility_evaluator as evaluator,
)
from src.research.strategy import (
    generation2c_sized_trade_replay_ingress as ingress,
)


def _module():
    from src.research.strategy import generation2c_production_invocation

    return generation2c_production_invocation


def test_replay_bound_invocation_no_longer_accepts_caller_supplied_trades() -> None:
    module = _module()
    signature = inspect.signature(module.invoke_generation2c_production)

    assert "trades" not in signature.parameters


def test_replay_bound_invocation_imports_authoritative_ingress() -> None:
    module = _module()

    assert hasattr(
        module,
        "ingest_generation2c_sized_trade_replay",
    )


def test_replay_bound_invocation_uses_ingress_before_runner(monkeypatch) -> None:
    module = _module()

    events: list[str] = []

    ingress_result = ingress.Generation2CSizedTradeReplayIngressResult(
        replay_semantic_identity=ingress.GENERATION2C_REPLAY_SEMANTIC_IDENTITY,
        replay_artifact_identity=ingress.GENERATION2C_REPLAY_ARTIFACT_IDENTITY,
        trade_count=1,
        trades=(
            evaluator.ExposureTrade(
                strategy_id=ingress.GENERATION2C_STRATEGY_IDS[0],
                signal_timestamp=__import__("datetime").datetime(2020, 1, 1, 0, 0),
                entry_timestamp=__import__("datetime").datetime(2020, 1, 1, 0, 1),
                exit_timestamp=__import__("datetime").datetime(2020, 1, 1, 0, 2),
                position_multiplier=__import__("decimal").Decimal("1"),
            ),
        ),
    )

    def fake_ingress():
        events.append("ingress")
        return ingress_result

    def fake_runner(**kwargs):
        events.append("runner")
        assert kwargs["trades"] is ingress_result.trades
        raise RuntimeError("stop-after-runner-binding-check")

    monkeypatch.setattr(
        module,
        "ingest_generation2c_sized_trade_replay",
        fake_ingress,
    )
    monkeypatch.setattr(
        module,
        "run_generation2c_portfolio_feasibility",
        fake_runner,
    )
    monkeypatch.setattr(
        module,
        "_verify_repository_authority",
        lambda repository_root: None,
    )
    monkeypatch.setattr(
        module,
        "_load_and_verify_generation2b_artifact",
        lambda repository_root: {},
    )

    with pytest.raises(
        RuntimeError,
        match="stop-after-runner-binding-check",
    ):
        module.invoke_generation2c_production(
            generation2b_semantic_identity=(
                module.GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
            ),
            generation2b_artifact_identity=(
                module.GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
            ),
            target_risk_fraction=module.GENERATION2C_TARGET_RISK_FRACTION,
            strategy_hypothesis_ids=module.GENERATION2C_STRATEGY_IDS,
            repository_root=Path("."),
        )

    assert events == ["ingress", "runner"]


def test_replay_bound_invocation_rejects_wrong_ingress_result_type(
    monkeypatch,
) -> None:
    module = _module()

    monkeypatch.setattr(
        module,
        "_verify_repository_authority",
        lambda repository_root: None,
    )
    monkeypatch.setattr(
        module,
        "_load_and_verify_generation2b_artifact",
        lambda repository_root: {},
    )
    monkeypatch.setattr(
        module,
        "ingest_generation2c_sized_trade_replay",
        lambda: object(),
        raising=False,
    )

    with pytest.raises(TypeError):
        module.invoke_generation2c_production(
            generation2b_semantic_identity=(
                module.GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
            ),
            generation2b_artifact_identity=(
                module.GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
            ),
            target_risk_fraction=module.GENERATION2C_TARGET_RISK_FRACTION,
            strategy_hypothesis_ids=module.GENERATION2C_STRATEGY_IDS,
            repository_root=Path("."),
        )


def test_replay_bound_invocation_rejects_ingress_identity_mismatch(
    monkeypatch,
) -> None:
    module = _module()

    corrupted = ingress.Generation2CSizedTradeReplayIngressResult(
        replay_semantic_identity="sha256:" + "a" * 64,
        replay_artifact_identity=ingress.GENERATION2C_REPLAY_ARTIFACT_IDENTITY,
        trade_count=1,
        trades=(
            evaluator.ExposureTrade(
                strategy_id=ingress.GENERATION2C_STRATEGY_IDS[0],
                signal_timestamp=__import__("datetime").datetime(2020, 1, 1, 0, 0),
                entry_timestamp=__import__("datetime").datetime(2020, 1, 1, 0, 1),
                exit_timestamp=__import__("datetime").datetime(2020, 1, 1, 0, 2),
                position_multiplier=__import__("decimal").Decimal("1"),
            ),
        ),
    )

    monkeypatch.setattr(
        module,
        "_verify_repository_authority",
        lambda repository_root: None,
    )
    monkeypatch.setattr(
        module,
        "_load_and_verify_generation2b_artifact",
        lambda repository_root: {},
    )
    monkeypatch.setattr(
        module,
        "ingest_generation2c_sized_trade_replay",
        lambda: corrupted,
        raising=False,
    )

    with pytest.raises(ValueError):
        module.invoke_generation2c_production(
            generation2b_semantic_identity=(
                module.GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
            ),
            generation2b_artifact_identity=(
                module.GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
            ),
            target_risk_fraction=module.GENERATION2C_TARGET_RISK_FRACTION,
            strategy_hypothesis_ids=module.GENERATION2C_STRATEGY_IDS,
            repository_root=Path("."),
        )


def test_replay_bound_invocation_does_not_create_production_artifact() -> None:
    assert not Path(
        "results/strategy_research/generation_2c/"
        "portfolio_feasibility_result.json"
    ).exists()
