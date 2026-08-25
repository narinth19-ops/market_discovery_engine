from __future__ import annotations

from pathlib import Path

import pytest

from tests.research.strategy.test_generation2c_portfolio_feasibility_result_structure import (
    _episodes,
    _family,
    _pairwise,
    _strategy_exposure,
    _tail,
    _yearly,
)

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    GENERATION2C_STRATEGY_IDS,
)
from src.research.strategy.generation2c_portfolio_feasibility_result import (
    GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY,
    GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY,
    GENERATION2C_TARGET_RISK_FRACTION,
    Generation2CPortfolioFeasibilityResult,
    compute_generation2c_portfolio_feasibility_result_identity,
)


def _materialize(module, **changes):
    values = {
        "generation2b_semantic_identity": (
            GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
        ),
        "generation2b_artifact_identity": (
            GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
        ),
        "target_risk_fraction": GENERATION2C_TARGET_RISK_FRACTION,
        "strategy_hypothesis_ids": GENERATION2C_STRATEGY_IDS,
        "family_concurrency": _family(),
        "yearly_concurrency": _yearly(),
        "strategy_exposure": _strategy_exposure(),
        "pairwise_overlap": _pairwise(),
        "strategy_tail_concentration": _tail(),
        "contiguous_exposure_episodes": _episodes(),
    }
    values.update(changes)

    return module.materialize_generation2c_portfolio_feasibility_result(
        **values
    )


def test_materializer_surface_exists() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    assert hasattr(
        module,
        "materialize_generation2c_portfolio_feasibility_result",
    )


def test_materializer_returns_canonical_result() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    result = _materialize(module)

    assert isinstance(
        result,
        Generation2CPortfolioFeasibilityResult,
    )
    assert result.result_version == 1


def test_materializer_binds_exact_frozen_upstream_authority() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    result = _materialize(module)

    assert (
        result.generation2b_semantic_identity
        == GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
    )
    assert (
        result.generation2b_artifact_identity
        == GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
    )
    assert (
        result.target_risk_fraction
        == GENERATION2C_TARGET_RISK_FRACTION
    )


@pytest.mark.parametrize(
    ("field", "value"),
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
def test_materializer_rejects_wrong_upstream_authority(
    field: str,
    value: str,
) -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    with pytest.raises(ValueError):
        _materialize(
            module,
            **{field: value},
        )


def test_materializer_preserves_exact_strategy_family() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    result = _materialize(module)

    assert result.strategy_hypothesis_ids == GENERATION2C_STRATEGY_IDS


def test_materializer_rejects_incomplete_strategy_family() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    with pytest.raises(ValueError):
        _materialize(
            module,
            strategy_hypothesis_ids=GENERATION2C_STRATEGY_IDS[:-1],
        )


def test_materializer_preserves_family_concurrency_exactly() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    family = _family()

    result = _materialize(
        module,
        family_concurrency=family,
    )

    assert result.family_concurrency is family


def test_materializer_preserves_yearly_concurrency_exactly() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    yearly = _yearly()

    result = _materialize(
        module,
        yearly_concurrency=yearly,
    )

    assert result.yearly_concurrency is yearly


def test_materializer_preserves_strategy_exposure_exactly() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    strategy_exposure = _strategy_exposure()

    result = _materialize(
        module,
        strategy_exposure=strategy_exposure,
    )

    assert result.strategy_exposure is strategy_exposure


def test_materializer_preserves_pairwise_overlap_exactly() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    pairwise = _pairwise()

    result = _materialize(
        module,
        pairwise_overlap=pairwise,
    )

    assert result.pairwise_overlap is pairwise


def test_materializer_preserves_tail_concentration_exactly() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    tail = _tail()

    result = _materialize(
        module,
        strategy_tail_concentration=tail,
    )

    assert result.strategy_tail_concentration is tail


def test_materializer_preserves_episode_collection_exactly() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    episodes = _episodes()

    result = _materialize(
        module,
        contiguous_exposure_episodes=episodes,
    )

    assert result.contiguous_exposure_episodes is episodes


def test_materializer_produces_deterministic_semantic_identity() -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    first = _materialize(module)
    second = _materialize(module)

    assert first == second

    assert (
        compute_generation2c_portfolio_feasibility_result_identity(first)
        ==
        compute_generation2c_portfolio_feasibility_result_identity(second)
    )


def test_materializer_does_not_write_files(
    tmp_path: Path,
    monkeypatch,
) -> None:
    from src.research.strategy import (
        generation2c_portfolio_feasibility_materializer as module,
    )

    def forbidden_write(*args, **kwargs):
        raise AssertionError(
            "pure Generation-2C materializer must not write filesystem"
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

    _materialize(module)
