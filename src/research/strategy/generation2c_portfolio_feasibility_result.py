"""Immutable Generation-2C portfolio-feasibility canonical result boundary."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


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

        for name in (
            "family_concurrency",
            "yearly_concurrency",
            "strategy_exposure",
            "pairwise_overlap",
            "strategy_tail_concentration",
            "contiguous_exposure_episodes",
        ):
            if not isinstance(
                getattr(self, name),
                tuple,
            ):
                raise TypeError(
                    f"{name} must be tuple"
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
        "strategy_hypothesis_ids": list(
            result.strategy_hypothesis_ids
        ),
        "family_concurrency": list(
            result.family_concurrency
        ),
        "yearly_concurrency": list(
            result.yearly_concurrency
        ),
        "strategy_exposure": list(
            result.strategy_exposure
        ),
        "pairwise_overlap": list(
            result.pairwise_overlap
        ),
        "strategy_tail_concentration": list(
            result.strategy_tail_concentration
        ),
        "contiguous_exposure_episodes": list(
            result.contiguous_exposure_episodes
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
