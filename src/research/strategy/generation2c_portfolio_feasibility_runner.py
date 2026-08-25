"""Pure in-memory Generation-2C portfolio-feasibility execution runner."""

from __future__ import annotations

from dataclasses import dataclass

from .generation2c_portfolio_feasibility_evaluator import (
    GENERATION2C_STRATEGY_IDS,
    GENERATION2C_TARGET_RISK_FRACTION,
    ExposureTrade,
    aggregate_concurrent_exposure,
    build_generation2c_contiguous_exposure_episodes,
    compute_generation2c_strategy_tail_concentration,
    evaluate_generation2c_pairwise_overlap,
    summarize_generation2c_family_concurrency,
    summarize_generation2c_strategy_exposure,
    summarize_generation2c_yearly_concurrency,
    verify_generation2c_upstream_authority,
)
from .generation2c_portfolio_feasibility_materializer import (
    materialize_generation2c_portfolio_feasibility_result,
)
from .generation2c_portfolio_feasibility_result import (
    GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY,
    GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY,
    Generation2CPortfolioFeasibilityResult,
    compute_generation2c_portfolio_feasibility_result_identity,
)


@dataclass(frozen=True)
class Generation2CPortfolioFeasibilityRunnerResult:
    canonical_result: Generation2CPortfolioFeasibilityResult
    semantic_result_identity: str

    def __post_init__(self) -> None:
        if not isinstance(
            self.canonical_result,
            Generation2CPortfolioFeasibilityResult,
        ):
            raise TypeError(
                "canonical_result must be "
                "Generation2CPortfolioFeasibilityResult"
            )

        if (
            not isinstance(self.semantic_result_identity, str)
            or not self.semantic_result_identity.startswith("sha256:")
            or len(self.semantic_result_identity) != 71
            or any(
                char not in "0123456789abcdef"
                for char in self.semantic_result_identity[7:]
            )
        ):
            raise ValueError(
                "semantic_result_identity must be sha256 identity"
            )


def _verify_runner_authority(
    *,
    generation2b_semantic_identity: str,
    generation2b_artifact_identity: str,
    target_risk_fraction: str,
    strategy_hypothesis_ids: tuple[str, ...],
) -> None:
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

    if target_risk_fraction != str(
        GENERATION2C_TARGET_RISK_FRACTION
    ):
        raise ValueError(
            "target_risk_fraction must be 0.001"
        )

    if (
        not isinstance(strategy_hypothesis_ids, tuple)
        or strategy_hypothesis_ids
        != GENERATION2C_STRATEGY_IDS
    ):
        raise ValueError(
            "strategy_hypothesis_ids must match exact "
            "frozen Generation-2C family and order"
        )


def run_generation2c_portfolio_feasibility(
    *,
    generation2b_semantic_identity: str,
    generation2b_artifact_identity: str,
    target_risk_fraction: str,
    strategy_hypothesis_ids: tuple[str, ...],
    trades: tuple[ExposureTrade, ...],
) -> Generation2CPortfolioFeasibilityRunnerResult:
    _verify_runner_authority(
        generation2b_semantic_identity=(
            generation2b_semantic_identity
        ),
        generation2b_artifact_identity=(
            generation2b_artifact_identity
        ),
        target_risk_fraction=target_risk_fraction,
        strategy_hypothesis_ids=strategy_hypothesis_ids,
    )

    verify_generation2c_upstream_authority(
        semantic_identity=(
            generation2b_semantic_identity.removeprefix("sha256:")
        ),
        artifact_identity=(
            generation2b_artifact_identity.removeprefix("sha256:")
        ),
        target_risk_fraction=GENERATION2C_TARGET_RISK_FRACTION,
    )

    if not isinstance(trades, tuple):
        raise TypeError("trades must be tuple")

    if any(
        not isinstance(trade, ExposureTrade)
        for trade in trades
    ):
        raise TypeError(
            "trades must contain ExposureTrade"
        )

    ordered_trades = tuple(
        sorted(
            trades,
            key=lambda trade: (
                GENERATION2C_STRATEGY_IDS.index(
                    trade.strategy_id
                ),
                trade.signal_timestamp
                if trade.signal_timestamp is not None
                else trade.entry_timestamp,
                trade.entry_timestamp,
                trade.exit_timestamp,
                trade.position_multiplier,
            ),
        )
    )

    exposure = aggregate_concurrent_exposure(
        ordered_trades
    )

    family_concurrency = (
        summarize_generation2c_family_concurrency(
            exposure
        )
    )

    yearly_mapping = (
        summarize_generation2c_yearly_concurrency(
            exposure
        )
    )
    yearly_concurrency = tuple(
        (year, yearly_mapping[year])
        for year in sorted(yearly_mapping)
    )

    family_exposure_minute_count = len(exposure)

    strategy_exposure = tuple(
        summarize_generation2c_strategy_exposure(
            trades=tuple(
                trade
                for trade in ordered_trades
                if trade.strategy_id == strategy_id
            ),
            family_exposure_minute_count=(
                family_exposure_minute_count
            ),
        )
        for strategy_id in GENERATION2C_STRATEGY_IDS
    )

    pairwise_items = []

    for left_index, left_strategy_id in enumerate(
        GENERATION2C_STRATEGY_IDS
    ):
        left_trades = tuple(
            trade
            for trade in ordered_trades
            if trade.strategy_id == left_strategy_id
        )

        for right_strategy_id in (
            GENERATION2C_STRATEGY_IDS[left_index + 1:]
        ):
            right_trades = tuple(
                trade
                for trade in ordered_trades
                if trade.strategy_id == right_strategy_id
            )

            pairwise_items.append(
                (
                    left_strategy_id,
                    right_strategy_id,
                    evaluate_generation2c_pairwise_overlap(
                        left=left_trades,
                        right=right_trades,
                    ),
                )
            )

    pairwise_overlap = tuple(pairwise_items)

    strategy_tail_concentration = (
        compute_generation2c_strategy_tail_concentration(
            exposure,
            strategy_ids=GENERATION2C_STRATEGY_IDS,
        )
    )

    contiguous_exposure_episodes = (
        build_generation2c_contiguous_exposure_episodes(
            exposure
        )
    )

    canonical_result = (
        materialize_generation2c_portfolio_feasibility_result(
            generation2b_semantic_identity=(
                generation2b_semantic_identity
            ),
            generation2b_artifact_identity=(
                generation2b_artifact_identity
            ),
            target_risk_fraction=target_risk_fraction,
            strategy_hypothesis_ids=(
                strategy_hypothesis_ids
            ),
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
    )

    semantic_result_identity = (
        compute_generation2c_portfolio_feasibility_result_identity(
            canonical_result
        )
    )

    return Generation2CPortfolioFeasibilityRunnerResult(
        canonical_result=canonical_result,
        semantic_result_identity=semantic_result_identity,
    )
