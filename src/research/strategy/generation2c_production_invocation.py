"""Generation-2C production invocation authority boundary."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import subprocess
from typing import Mapping

from .generation2c_portfolio_feasibility_evaluator import (
    GENERATION2C_STRATEGY_IDS,
    GENERATION2C_TARGET_RISK_FRACTION as _TARGET_RISK_FRACTION,
)
from .generation2c_portfolio_feasibility_publication import (
    Generation2CPortfolioFeasibilityPublicationResult,
    publish_generation2c_portfolio_feasibility_result,
)
from .generation2c_portfolio_feasibility_result import (
    GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY,
    GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY,
)
from .generation2c_portfolio_feasibility_runner import (
    run_generation2c_portfolio_feasibility,
)
from .generation2c_external_production_source_authority import (
    load_generation2c_external_production_source_authority,
    verify_generation2c_external_production_source_authority,
)
from .generation2c_sized_trade_replay_ingress import (
    GENERATION2C_REPLAY_ARTIFACT_IDENTITY,
    GENERATION2C_REPLAY_SEMANTIC_IDENTITY,
    Generation2CSizedTradeReplayIngressResult,
    ingest_generation2c_sized_trade_replay,
)


GENERATION2C_TARGET_RISK_FRACTION = str(_TARGET_RISK_FRACTION)

GENERATION2C_FROZEN_G2B_ARTIFACT_SHA256 = (
    "2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)

GENERATION2C_PRODUCTION_OUTPUT_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_result.json"
)

GENERATION2C_FROZEN_G2B_ARTIFACT_PATH = Path(
    "results/strategy_research/generation_2b/"
    "corrected_execution_result.json"
)


@dataclass(frozen=True)
class Generation2CProductionInvocationResult:
    """Immutable result returned only after authorized publication."""

    publication_result: Generation2CPortfolioFeasibilityPublicationResult

    def __post_init__(self) -> None:
        if not isinstance(
            self.publication_result,
            Generation2CPortfolioFeasibilityPublicationResult,
        ):
            raise TypeError(
                "publication_result must be "
                "Generation2CPortfolioFeasibilityPublicationResult"
            )


def _verify_requested_authority(
    *,
    generation2b_semantic_identity: str,
    generation2b_artifact_identity: str,
    target_risk_fraction: str,
    strategy_hypothesis_ids: tuple[str, ...],
) -> None:
    """Reject unauthorized science before consulting or calling the runner."""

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
        raise ValueError("target_risk_fraction must be 0.001")

    if (
        not isinstance(strategy_hypothesis_ids, tuple)
        or strategy_hypothesis_ids != GENERATION2C_STRATEGY_IDS
    ):
        raise ValueError(
            "strategy_hypothesis_ids must match exact frozen "
            "Generation-2C family and order"
        )


def _git_output(repository_root: Path, *arguments: str) -> str:
    completed = subprocess.run(
        ("git", *arguments),
        cwd=repository_root,
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip()


def _verify_repository_authority(repository_root: Path) -> None:
    if not isinstance(repository_root, Path):
        raise TypeError("repository_root must be Path")

    if _git_output(
        repository_root,
        "status",
        "--porcelain",
        "--untracked-files=all",
    ):
        raise ValueError(
            "working tree must be clean before Generation-2C invocation"
        )


def _load_and_verify_generation2b_artifact(
    repository_root: Path,
) -> Mapping[str, object]:
    path = repository_root / GENERATION2C_FROZEN_G2B_ARTIFACT_PATH

    try:
        artifact_bytes = path.read_bytes()
    except OSError as exc:
        raise ValueError(
            "frozen Generation-2B artifact is unavailable"
        ) from exc

    if hashlib.sha256(artifact_bytes).hexdigest() != (
        GENERATION2C_FROZEN_G2B_ARTIFACT_SHA256
    ):
        raise ValueError("Generation-2B artifact SHA-256 mismatch")

    try:
        document = json.loads(artifact_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(
            "frozen Generation-2B artifact is not canonical JSON"
        ) from exc

    if not isinstance(document, Mapping):
        raise ValueError("Generation-2B artifact must be a JSON object")

    if (
        document.get("execution_result_identity")
        != GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
    ):
        raise ValueError(
            "Generation-2B artifact semantic identity mismatch"
        )

    if document.get("target_risk_fraction") != str(
        GENERATION2C_TARGET_RISK_FRACTION
    ):
        raise ValueError(
            "Generation-2B artifact target risk mismatch"
        )

    strategy_results = document.get("strategy_results")
    if not isinstance(strategy_results, list) or tuple(
        item.get("strategy_hypothesis_id")
        for item in strategy_results
        if isinstance(item, Mapping)
    ) != GENERATION2C_STRATEGY_IDS:
        raise ValueError(
            "Generation-2B artifact strategy family mismatch"
        )

    return document


def _verify_ingress_result(
    ingress_result: object,
) -> Generation2CSizedTradeReplayIngressResult:
    if type(ingress_result) is not Generation2CSizedTradeReplayIngressResult:
        raise TypeError(
            "ingress result must be exact "
            "Generation2CSizedTradeReplayIngressResult"
        )

    if ingress_result.replay_semantic_identity != (
        GENERATION2C_REPLAY_SEMANTIC_IDENTITY
    ):
        raise ValueError("Generation-2C replay semantic identity mismatch")

    if ingress_result.replay_artifact_identity != (
        GENERATION2C_REPLAY_ARTIFACT_IDENTITY
    ):
        raise ValueError("Generation-2C replay artifact identity mismatch")

    return ingress_result


def invoke_generation2c_production(
    *,
    generation2b_semantic_identity: str,
    generation2b_artifact_identity: str,
    target_risk_fraction: str,
    strategy_hypothesis_ids: tuple[str, ...],
    repository_root: Path = Path("."),
) -> Generation2CProductionInvocationResult:
    """Verify frozen authority, run once, then use canonical publication."""

    _verify_requested_authority(
        generation2b_semantic_identity=generation2b_semantic_identity,
        generation2b_artifact_identity=generation2b_artifact_identity,
        target_risk_fraction=target_risk_fraction,
        strategy_hypothesis_ids=strategy_hypothesis_ids,
    )
    _verify_repository_authority(repository_root)
    source_authority = (
        load_generation2c_external_production_source_authority()
    )
    verify_generation2c_external_production_source_authority(
        authority=source_authority,
        repository_root=repository_root,
    )
    _load_and_verify_generation2b_artifact(repository_root)
    ingress_result = _verify_ingress_result(
        ingest_generation2c_sized_trade_replay()
    )

    runner_result = run_generation2c_portfolio_feasibility(
        generation2b_semantic_identity=generation2b_semantic_identity,
        generation2b_artifact_identity=generation2b_artifact_identity,
        target_risk_fraction=target_risk_fraction,
        strategy_hypothesis_ids=strategy_hypothesis_ids,
        trades=ingress_result.trades,
    )

    publication_result = (
        publish_generation2c_portfolio_feasibility_result(
            runner_result,
            results_root=repository_root / "results",
        )
    )

    if publication_result.output_path != (
        repository_root / GENERATION2C_PRODUCTION_OUTPUT_PATH
    ):
        raise ValueError("Generation-2C publication path mismatch")

    return Generation2CProductionInvocationResult(
        publication_result=publication_result
    )
