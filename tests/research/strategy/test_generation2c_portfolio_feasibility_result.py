from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from tests.research.strategy.test_generation2c_portfolio_feasibility_result_structure import (
    _episodes,
    _family,
    _pairwise,
    _strategy_exposure,
    _tail,
    _yearly,
)


G2B_SEMANTIC_IDENTITY = (
    "sha256:"
    "4afa59595084a5cf4065dcb38e4216f"
    "bd5916cb507a52ec3186bae403dad7393"
)

G2B_ARTIFACT_IDENTITY = (
    "sha256:"
    "2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)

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
        generation2c_portfolio_feasibility_result,
    )

    return generation2c_portfolio_feasibility_result


def _result(module, **changes):
    values = {
        "result_version": 1,
        "generation2b_semantic_identity": G2B_SEMANTIC_IDENTITY,
        "generation2b_artifact_identity": G2B_ARTIFACT_IDENTITY,
        "target_risk_fraction": "0.001",
        "strategy_hypothesis_ids": STRATEGY_IDS,
        "family_concurrency": _family(),
        "yearly_concurrency": _yearly(),
        "strategy_exposure": _strategy_exposure(),
        "pairwise_overlap": _pairwise(),
        "strategy_tail_concentration": _tail(),
        "contiguous_exposure_episodes": _episodes(),
    }
    values.update(changes)

    return module.Generation2CPortfolioFeasibilityResult(**values)


def test_generation2c_canonical_result_surface_exists() -> None:
    module = _module()

    assert hasattr(
        module,
        "Generation2CPortfolioFeasibilityResult",
    )
    assert hasattr(
        module,
        "compute_generation2c_portfolio_feasibility_result_identity",
    )


def test_result_version_is_frozen() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(
            module,
            result_version=2,
        )


@pytest.mark.parametrize(
    "field",
    [
        "generation2b_semantic_identity",
        "generation2b_artifact_identity",
    ],
)
def test_upstream_authority_fields_require_sha256(
    field: str,
) -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(
            module,
            **{field: "not-sha256"},
        )


def test_generation2b_semantic_authority_is_frozen() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(
            module,
            generation2b_semantic_identity=(
                "sha256:" + "a" * 64
            ),
        )


def test_generation2b_artifact_authority_is_frozen() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(
            module,
            generation2b_artifact_identity=(
                "sha256:" + "b" * 64
            ),
        )


def test_target_risk_fraction_is_frozen() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(
            module,
            target_risk_fraction="0.002",
        )


def test_strategy_family_is_exact_and_ordered() -> None:
    module = _module()

    with pytest.raises(ValueError):
        _result(
            module,
            strategy_hypothesis_ids=STRATEGY_IDS[:-1],
        )

    with pytest.raises(ValueError):
        _result(
            module,
            strategy_hypothesis_ids=tuple(
                reversed(STRATEGY_IDS)
            ),
        )


def test_semantic_identity_is_deterministic() -> None:
    module = _module()

    first = (
        module.compute_generation2c_portfolio_feasibility_result_identity(
            _result(module)
        )
    )
    second = (
        module.compute_generation2c_portfolio_feasibility_result_identity(
            _result(module)
        )
    )

    assert first == second
    assert first.startswith("sha256:")
    assert len(first) == 71



def test_canonical_result_is_immutable() -> None:
    module = _module()

    result = _result(module)

    with pytest.raises(
        (FrozenInstanceError, AttributeError),
    ):
        result.result_version = 2
