from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

from tests.research.strategy.test_generation2c_portfolio_feasibility_result_structure import (
    _episodes,
    _family,
    _pairwise,
    _result,
    _strategy_exposure,
    _tail,
    _yearly,
)
from src.research.strategy.generation2c_portfolio_feasibility_result import (
    compute_generation2c_portfolio_feasibility_result_identity,
)


def _identity(result) -> str:
    return compute_generation2c_portfolio_feasibility_result_identity(
        result
    )


def test_identity_binds_family_concurrency_semantics() -> None:
    original = _result()
    family = _family()

    changed = replace(
        family,
        exposure_minute_count=(
            family.exposure_minute_count + 1
        ),
    )

    assert _identity(original) != _identity(
        _result(family_concurrency=changed)
    )


def test_identity_binds_yearly_concurrency_semantics() -> None:
    original = _result()
    year, summary = _yearly()[0]

    changed_summary = replace(
        summary,
        mean_summed_position_multiplier=Decimal("2"),
    )

    assert _identity(original) != _identity(
        _result(
            yearly_concurrency=(
                (year, changed_summary),
            )
        )
    )


def test_identity_binds_strategy_exposure_semantics() -> None:
    original = _result()
    values = list(_strategy_exposure())

    values[0] = replace(
        values[0],
        exposed_minute_count=(
            values[0].exposed_minute_count + 1
        ),
    )

    assert _identity(original) != _identity(
        _result(strategy_exposure=tuple(values))
    )


def test_identity_binds_pairwise_overlap_semantics() -> None:
    original = _result()
    values = list(_pairwise())

    left, right, overlap = values[0]

    values[0] = (
        left,
        right,
        replace(
            overlap,
            signal_jaccard=Decimal("0.5"),
        ),
    )

    assert _identity(original) != _identity(
        _result(pairwise_overlap=tuple(values))
    )


def test_identity_binds_tail_concentration_semantics() -> None:
    original = _result()
    tail = _tail()

    changed = replace(
        tail,
        p95_threshold=Decimal("2"),
    )

    assert _identity(original) != _identity(
        _result(strategy_tail_concentration=changed)
    )


def test_identity_binds_tail_strategy_contribution_semantics() -> None:
    original = _result()
    tail = _tail()

    contributions = list(tail.strategy_contributions)

    contributions[0] = replace(
        contributions[0],
        p95_contribution_count=1,
        p95_contribution_share=Decimal("1"),
    )

    changed = replace(
        tail,
        strategy_contributions=tuple(contributions),
    )

    assert _identity(original) != _identity(
        _result(strategy_tail_concentration=changed)
    )


def test_identity_binds_contiguous_episode_semantics() -> None:
    original = _result()
    episodes = list(_episodes())

    episodes[0] = replace(
        episodes[0],
        peak_summed_position_multiplier=Decimal("2"),
    )

    assert _identity(original) != _identity(
        _result(
            contiguous_exposure_episodes=tuple(episodes)
        )
    )


def test_identity_is_repeatable_for_equivalent_nested_result() -> None:
    first = _result()
    second = _result()

    assert first == second
    assert _identity(first) == _identity(second)


def test_identity_has_canonical_sha256_shape() -> None:
    identity = _identity(_result())

    assert identity.startswith("sha256:")
    assert len(identity) == 71
