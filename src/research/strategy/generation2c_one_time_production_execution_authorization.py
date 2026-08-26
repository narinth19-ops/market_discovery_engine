"""One-time production execution authorization for Generation-2C."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re

from .generation2c_production_release_preflight_authority import (
    Generation2CProductionReleaseAuthority,
    preflight_generation2c_production_release,
)


GENERATION2C_ONE_TIME_EXECUTION_AUTHORIZATION_NAMESPACE = (
    "MDE_GENERATION2C_ONE_TIME_PRODUCTION_EXECUTION_AUTHORIZATION_V1"
)

GENERATION2C_MAXIMUM_AUTHORIZED_EXECUTION_COUNT = 1

_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")


def _require_sha256(value: str, name: str) -> None:
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise ValueError(f"{name} must be sha256 identity")


def compute_generation2c_one_time_execution_authorization_identity(
    *,
    authorization_namespace: str,
    repository_branch: str,
    external_source_authority_identity: str,
    generation2b_sizing_replay_authority_identity: str,
    generation2b_semantic_identity: str,
    generation2b_artifact_identity: str,
    generation2b_artifact_sha256: str,
    target_risk_fraction: str,
    strategy_hypothesis_ids: tuple[str, ...],
    production_destination: Path,
    maximum_execution_count: int,
) -> str:
    """Compute deterministic identity over the exact execution authorization."""

    if not isinstance(production_destination, Path):
        raise TypeError("production_destination must be Path")

    document = {
        "authorization_namespace": authorization_namespace,
        "repository_branch": repository_branch,
        "external_source_authority_identity": (
            external_source_authority_identity
        ),
        "generation2b_sizing_replay_authority_identity": (
            generation2b_sizing_replay_authority_identity
        ),
        "generation2b_semantic_identity": generation2b_semantic_identity,
        "generation2b_artifact_identity": generation2b_artifact_identity,
        "generation2b_artifact_sha256": generation2b_artifact_sha256,
        "target_risk_fraction": target_risk_fraction,
        "strategy_hypothesis_ids": list(strategy_hypothesis_ids),
        "production_destination": production_destination.as_posix(),
        "maximum_execution_count": maximum_execution_count,
    }

    canonical = json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return "sha256:" + sha256(canonical).hexdigest()


@dataclass(frozen=True)
class Generation2COneTimeProductionExecutionAuthorization:
    """Frozen authorization for exactly one canonical G2C execution."""

    authorization_namespace: str
    repository_branch: str
    external_source_authority_identity: str
    generation2b_sizing_replay_authority_identity: str
    generation2b_semantic_identity: str
    generation2b_artifact_identity: str
    generation2b_artifact_sha256: str
    target_risk_fraction: str
    strategy_hypothesis_ids: tuple[str, ...]
    production_destination: Path
    maximum_execution_count: int
    authorization_identity: str

    def __post_init__(self) -> None:
        if self.authorization_namespace != (
            GENERATION2C_ONE_TIME_EXECUTION_AUTHORIZATION_NAMESPACE
        ):
            raise ValueError("authorization_namespace mismatch")

        if self.maximum_execution_count != (
            GENERATION2C_MAXIMUM_AUTHORIZED_EXECUTION_COUNT
        ):
            raise ValueError("maximum_execution_count must be exactly 1")

        _require_sha256(
            self.external_source_authority_identity,
            "external_source_authority_identity",
        )
        _require_sha256(
            self.generation2b_sizing_replay_authority_identity,
            "generation2b_sizing_replay_authority_identity",
        )
        _require_sha256(
            self.generation2b_semantic_identity,
            "generation2b_semantic_identity",
        )
        _require_sha256(
            self.generation2b_artifact_identity,
            "generation2b_artifact_identity",
        )

        if not isinstance(self.generation2b_artifact_sha256, str):
            raise TypeError("generation2b_artifact_sha256 must be str")

        if not isinstance(self.strategy_hypothesis_ids, tuple):
            raise TypeError("strategy_hypothesis_ids must be tuple")

        if not isinstance(self.production_destination, Path):
            raise TypeError("production_destination must be Path")

        _require_sha256(
            self.authorization_identity,
            "authorization_identity",
        )

        expected_identity = (
            compute_generation2c_one_time_execution_authorization_identity(
                authorization_namespace=self.authorization_namespace,
                repository_branch=self.repository_branch,
                external_source_authority_identity=(
                    self.external_source_authority_identity
                ),
                generation2b_sizing_replay_authority_identity=(
                    self.generation2b_sizing_replay_authority_identity
                ),
                generation2b_semantic_identity=(
                    self.generation2b_semantic_identity
                ),
                generation2b_artifact_identity=(
                    self.generation2b_artifact_identity
                ),
                generation2b_artifact_sha256=(
                    self.generation2b_artifact_sha256
                ),
                target_risk_fraction=self.target_risk_fraction,
                strategy_hypothesis_ids=self.strategy_hypothesis_ids,
                production_destination=self.production_destination,
                maximum_execution_count=self.maximum_execution_count,
            )
        )

        if self.authorization_identity != expected_identity:
            raise ValueError("authorization_identity mismatch")


def authorize_generation2c_one_time_production_execution(
    *,
    authority: Generation2CProductionReleaseAuthority,
    repository_root: Path = Path("."),
) -> Generation2COneTimeProductionExecutionAuthorization:
    """Run verify-only preflight and issue deterministic one-time authority."""

    if type(authority) is not Generation2CProductionReleaseAuthority:
        raise TypeError("authority has wrong type")

    if not isinstance(repository_root, Path):
        raise TypeError("repository_root must be Path")

    preflight_result = preflight_generation2c_production_release(
        authority=authority,
        repository_root=repository_root,
    )

    expected_destination = repository_root / authority.production_destination

    if preflight_result.production_destination != expected_destination:
        raise ValueError("preflight production destination mismatch")

    maximum_execution_count = (
        GENERATION2C_MAXIMUM_AUTHORIZED_EXECUTION_COUNT
    )

    authorization_identity = (
        compute_generation2c_one_time_execution_authorization_identity(
            authorization_namespace=(
                GENERATION2C_ONE_TIME_EXECUTION_AUTHORIZATION_NAMESPACE
            ),
            repository_branch=authority.repository_branch,
            external_source_authority_identity=(
                authority.external_source_authority_identity
            ),
            generation2b_sizing_replay_authority_identity=(
                authority.generation2b_sizing_replay_authority_identity
            ),
            generation2b_semantic_identity=(
                authority.generation2b_semantic_identity
            ),
            generation2b_artifact_identity=(
                authority.generation2b_artifact_identity
            ),
            generation2b_artifact_sha256=(
                authority.generation2b_artifact_sha256
            ),
            target_risk_fraction=authority.target_risk_fraction,
            strategy_hypothesis_ids=authority.strategy_hypothesis_ids,
            production_destination=authority.production_destination,
            maximum_execution_count=maximum_execution_count,
        )
    )

    return Generation2COneTimeProductionExecutionAuthorization(
        authorization_namespace=(
            GENERATION2C_ONE_TIME_EXECUTION_AUTHORIZATION_NAMESPACE
        ),
        repository_branch=authority.repository_branch,
        external_source_authority_identity=(
            authority.external_source_authority_identity
        ),
        generation2b_sizing_replay_authority_identity=(
            authority.generation2b_sizing_replay_authority_identity
        ),
        generation2b_semantic_identity=(
            authority.generation2b_semantic_identity
        ),
        generation2b_artifact_identity=(
            authority.generation2b_artifact_identity
        ),
        generation2b_artifact_sha256=(
            authority.generation2b_artifact_sha256
        ),
        target_risk_fraction=authority.target_risk_fraction,
        strategy_hypothesis_ids=authority.strategy_hypothesis_ids,
        production_destination=authority.production_destination,
        maximum_execution_count=maximum_execution_count,
        authorization_identity=authorization_identity,
    )
