"""Immutable Generation-2C portfolio-feasibility canonical result boundary."""

from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
from datetime import datetime
from decimal import Decimal
import hashlib
import json
import re

from .generation2c_portfolio_feasibility_evaluator import (
    Generation2CExposureEpisode,
    Generation2CFamilyConcurrencyResult,
    Generation2CPairwiseOverlapResult,
    Generation2CStrategyExposureSummary,
    Generation2CStrategyTailConcentrationResult,
    Generation2CYearlyConcurrencySummary,
)


_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")

GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY = (
    "sha256:"
    "4afa59595084a5cf4065dcb38e4216f"
    "bd5916cb507a52ec3186bae403dad7393"
)

GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY = (
    "sha256:"
    "2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)

GENERATION2C_TARGET_RISK_FRACTION = "0.001"

GENERATION2C_STRATEGY_IDS = (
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


def _require_sha256(
    value: str,
    name: str,
) -> str:
    if (
        not isinstance(value, str)
        or _SHA256.fullmatch(value) is None
    ):
        raise ValueError(
            f"{name} must be sha256 identity"
        )

    return value


@dataclass(frozen=True)
class Generation2CPortfolioFeasibilityResult:
    result_version: int

    generation2b_semantic_identity: str
    generation2b_artifact_identity: str

    target_risk_fraction: str

    strategy_hypothesis_ids: tuple[str, ...]

    family_concurrency: tuple
    yearly_concurrency: tuple
    strategy_exposure: tuple
    pairwise_overlap: tuple
    strategy_tail_concentration: tuple
    contiguous_exposure_episodes: tuple

    def __post_init__(self) -> None:
        if (
            isinstance(self.result_version, bool)
            or not isinstance(self.result_version, int)
            or self.result_version != 1
        ):
            raise ValueError(
                "result_version must be 1"
            )

        _require_sha256(
            self.generation2b_semantic_identity,
            "generation2b_semantic_identity",
        )
        _require_sha256(
            self.generation2b_artifact_identity,
            "generation2b_artifact_identity",
        )

        if (
            self.generation2b_semantic_identity
            != GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
        ):
            raise ValueError(
                "Generation-2B semantic authority identity mismatch"
            )

        if (
            self.generation2b_artifact_identity
            != GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
        ):
            raise ValueError(
                "Generation-2B artifact byte identity mismatch"
            )

        if (
            self.target_risk_fraction
            != GENERATION2C_TARGET_RISK_FRACTION
        ):
            raise ValueError(
                "target_risk_fraction must be 0.001"
            )

        if (
            not isinstance(
                self.strategy_hypothesis_ids,
                tuple,
            )
            or self.strategy_hypothesis_ids
            != GENERATION2C_STRATEGY_IDS
        ):
            raise ValueError(
                "strategy_hypothesis_ids must match exact "
                "frozen Generation-2C family and order"
            )

        if not isinstance(
            self.family_concurrency,
            Generation2CFamilyConcurrencyResult,
        ):
            raise TypeError(
                "family_concurrency must be "
                "Generation2CFamilyConcurrencyResult"
            )

        if not isinstance(
            self.strategy_tail_concentration,
            Generation2CStrategyTailConcentrationResult,
        ):
            raise TypeError(
                "strategy_tail_concentration must be "
                "Generation2CStrategyTailConcentrationResult"
            )

        for name in (
            "yearly_concurrency",
            "strategy_exposure",
            "pairwise_overlap",
            "contiguous_exposure_episodes",
        ):
            if not isinstance(
                getattr(self, name),
                tuple,
            ):
                raise TypeError(
                    f"{name} must be tuple"
                )

        observed_years = []

        for item in self.yearly_concurrency:
            if (
                not isinstance(item, tuple)
                or len(item) != 2
            ):
                raise TypeError(
                    "yearly_concurrency entries must be "
                    "(year, Generation2CYearlyConcurrencySummary)"
                )

            year, summary = item

            if (
                isinstance(year, bool)
                or not isinstance(year, int)
            ):
                raise TypeError(
                    "yearly_concurrency year must be int"
                )

            if not isinstance(
                summary,
                Generation2CYearlyConcurrencySummary,
            ):
                raise TypeError(
                    "yearly_concurrency summary must be "
                    "Generation2CYearlyConcurrencySummary"
                )

            observed_years.append(year)

        if tuple(observed_years) != tuple(
            sorted(set(observed_years))
        ):
            raise ValueError(
                "yearly_concurrency must use ascending unique years"
            )

        if any(
            not isinstance(
                item,
                Generation2CStrategyExposureSummary,
            )
            for item in self.strategy_exposure
        ):
            raise TypeError(
                "strategy_exposure must contain "
                "Generation2CStrategyExposureSummary"
            )

        observed_strategy_ids = tuple(
            item.strategy_hypothesis_id
            for item in self.strategy_exposure
        )

        if observed_strategy_ids != GENERATION2C_STRATEGY_IDS:
            raise ValueError(
                "strategy_exposure must match exact "
                "frozen Generation-2C family and order"
            )

        expected_pairs = tuple(
            (
                left_strategy_id,
                right_strategy_id,
            )
            for left_index, left_strategy_id
            in enumerate(GENERATION2C_STRATEGY_IDS)
            for right_strategy_id
            in GENERATION2C_STRATEGY_IDS[
                left_index + 1:
            ]
        )

        observed_pairs = []

        for item in self.pairwise_overlap:
            if (
                not isinstance(item, tuple)
                or len(item) != 3
            ):
                raise TypeError(
                    "pairwise_overlap entries must be "
                    "(left_strategy_id, right_strategy_id, result)"
                )

            left_strategy_id, right_strategy_id, overlap = item

            if (
                not isinstance(left_strategy_id, str)
                or not isinstance(right_strategy_id, str)
            ):
                raise TypeError(
                    "pairwise strategy identities must be str"
                )

            if not isinstance(
                overlap,
                Generation2CPairwiseOverlapResult,
            ):
                raise TypeError(
                    "pairwise_overlap result must be "
                    "Generation2CPairwiseOverlapResult"
                )

            observed_pairs.append(
                (
                    left_strategy_id,
                    right_strategy_id,
                )
            )

        if tuple(observed_pairs) != expected_pairs:
            raise ValueError(
                "pairwise_overlap must match complete "
                "canonical Generation-2C pair family"
            )

        if any(
            not isinstance(
                episode,
                Generation2CExposureEpisode,
            )
            for episode in self.contiguous_exposure_episodes
        ):
            raise TypeError(
                "contiguous_exposure_episodes must contain "
                "Generation2CExposureEpisode"
            )

        episode_order = tuple(
            (
                episode.start_timestamp,
                episode.end_timestamp,
            )
            for episode in self.contiguous_exposure_episodes
        )

        if episode_order != tuple(sorted(episode_order)):
            raise ValueError(
                "contiguous_exposure_episodes must use "
                "canonical chronological order"
            )


def _canonical_semantic_value(
    value: object,
) -> object:
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError(
                "canonical Decimal value must be finite"
            )
        return str(value)

    if isinstance(value, datetime):
        return value.isoformat()

    if is_dataclass(value) and not isinstance(value, type):
        return {
            field.name: _canonical_semantic_value(
                getattr(value, field.name)
            )
            for field in fields(value)
        }

    if isinstance(value, tuple):
        return [
            _canonical_semantic_value(item)
            for item in value
        ]

    if isinstance(value, (str, int, bool)) or value is None:
        return value

    raise TypeError(
        "unsupported canonical semantic value type: "
        f"{type(value).__name__}"
    )


def _result_preimage(
    result: Generation2CPortfolioFeasibilityResult,
) -> dict[str, object]:
    return {
        "result_version": result.result_version,
        "generation2b_semantic_identity": (
            result.generation2b_semantic_identity
        ),
        "generation2b_artifact_identity": (
            result.generation2b_artifact_identity
        ),
        "target_risk_fraction": (
            result.target_risk_fraction
        ),
        "strategy_hypothesis_ids": (
            _canonical_semantic_value(
                result.strategy_hypothesis_ids
            )
        ),
        "family_concurrency": (
            _canonical_semantic_value(
                result.family_concurrency
            )
        ),
        "yearly_concurrency": (
            _canonical_semantic_value(
                result.yearly_concurrency
            )
        ),
        "strategy_exposure": (
            _canonical_semantic_value(
                result.strategy_exposure
            )
        ),
        "pairwise_overlap": (
            _canonical_semantic_value(
                result.pairwise_overlap
            )
        ),
        "strategy_tail_concentration": (
            _canonical_semantic_value(
                result.strategy_tail_concentration
            )
        ),
        "contiguous_exposure_episodes": (
            _canonical_semantic_value(
                result.contiguous_exposure_episodes
            )
        ),
    }

def compute_generation2c_portfolio_feasibility_result_identity(
    result: Generation2CPortfolioFeasibilityResult,
) -> str:
    if not isinstance(
        result,
        Generation2CPortfolioFeasibilityResult,
    ):
        raise TypeError(
            "result must be "
            "Generation2CPortfolioFeasibilityResult"
        )

    payload = json.dumps(
        _result_preimage(result),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return (
        "sha256:"
        + hashlib.sha256(payload).hexdigest()
    )
