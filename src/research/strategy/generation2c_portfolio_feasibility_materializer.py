"""Pure Generation-2C portfolio-feasibility result materializer."""

from __future__ import annotations

from .generation2c_portfolio_feasibility_result import (
    GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY,
    GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY,
    GENERATION2C_STRATEGY_IDS,
    GENERATION2C_TARGET_RISK_FRACTION,
    Generation2CPortfolioFeasibilityResult,
)


def materialize_generation2c_portfolio_feasibility_result(
    *,
    generation2b_semantic_identity: str,
    generation2b_artifact_identity: str,
    target_risk_fraction: str,
    strategy_hypothesis_ids: tuple[str, ...],
    family_concurrency,
    yearly_concurrency: tuple,
    strategy_exposure: tuple,
    pairwise_overlap: tuple,
    strategy_tail_concentration,
    contiguous_exposure_episodes: tuple,
) -> Generation2CPortfolioFeasibilityResult:
    if (
        generation2b_semantic_identity
        != GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
    ):
        raise ValueError(
            "Generation-2B semantic authority identity mismatch"
        )

    if (
        generation2b_artifact_identity
        != GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
    ):
        raise ValueError(
            "Generation-2B artifact byte identity mismatch"
        )

    if (
        target_risk_fraction
        != GENERATION2C_TARGET_RISK_FRACTION
    ):
        raise ValueError(
            "target_risk_fraction must be 0.001"
        )

    if strategy_hypothesis_ids != GENERATION2C_STRATEGY_IDS:
        raise ValueError(
            "strategy_hypothesis_ids must match exact "
            "frozen Generation-2C family and order"
        )

    return Generation2CPortfolioFeasibilityResult(
        result_version=1,
        generation2b_semantic_identity=(
            generation2b_semantic_identity
        ),
        generation2b_artifact_identity=(
            generation2b_artifact_identity
        ),
        target_risk_fraction=target_risk_fraction,
        strategy_hypothesis_ids=strategy_hypothesis_ids,
        family_concurrency=family_concurrency,
        yearly_concurrency=yearly_concurrency,
        strategy_exposure=strategy_exposure,
        pairwise_overlap=pairwise_overlap,
        strategy_tail_concentration=(
            strategy_tail_concentration
        ),
        contiguous_exposure_episodes=(
            contiguous_exposure_episodes
        ),
    )
