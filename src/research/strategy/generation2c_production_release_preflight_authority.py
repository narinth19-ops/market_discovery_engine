"""Verify Generation-2C production release state without executing it."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess

from .generation2b_trade_level_sizing_replay_execution_release import (
    GENERATION2B_REPLAY_EXECUTION_RELEASE_AUTHORITY_IDENTITY,
)
from .generation2c_external_production_source_authority import (
    GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_IDENTITY,
    load_generation2c_external_production_source_authority,
    verify_generation2c_external_production_source_authority,
)
from .generation2c_production_invocation import (
    GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY,
    GENERATION2C_FROZEN_G2B_ARTIFACT_SHA256,
    GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY,
    GENERATION2C_PRODUCTION_OUTPUT_PATH,
    GENERATION2C_STRATEGY_IDS,
    GENERATION2C_TARGET_RISK_FRACTION,
    _load_and_verify_generation2b_artifact,
)


GENERATION2C_PRODUCTION_BRANCH = "feature/interaction-discovery"
GENERATION2C_G2B_SIZING_REPLAY_AUTHORITY_IDENTITY = (
    GENERATION2B_REPLAY_EXECUTION_RELEASE_AUTHORITY_IDENTITY
)


@dataclass(frozen=True)
class Generation2CProductionReleaseAuthority:
    """Exact release-state composition authority for preflight."""

    repository_branch: str
    external_source_authority_identity: str
    generation2b_sizing_replay_authority_identity: str
    generation2b_semantic_identity: str
    generation2b_artifact_identity: str
    generation2b_artifact_sha256: str
    target_risk_fraction: str
    strategy_hypothesis_ids: tuple[str, ...]
    production_destination: Path

    def __post_init__(self) -> None:
        _verify_release_authority(self)


@dataclass(frozen=True)
class Generation2CProductionPreflightResult:
    """Positive result returned after verification only."""

    authorized: bool
    production_destination: Path

    def __post_init__(self) -> None:
        if self.authorized is not True:
            raise ValueError("authorized must be True")
        if not isinstance(self.production_destination, Path):
            raise TypeError("production_destination must be Path")


def _verify_release_authority(
    authority: Generation2CProductionReleaseAuthority,
) -> None:
    exact = {
        "repository_branch": GENERATION2C_PRODUCTION_BRANCH,
        "external_source_authority_identity": (
            GENERATION2C_EXTERNAL_SOURCE_AUTHORITY_IDENTITY
        ),
        "generation2b_sizing_replay_authority_identity": (
            GENERATION2C_G2B_SIZING_REPLAY_AUTHORITY_IDENTITY
        ),
        "generation2b_semantic_identity": (
            GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
        ),
        "generation2b_artifact_identity": (
            GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
        ),
        "generation2b_artifact_sha256": (
            GENERATION2C_FROZEN_G2B_ARTIFACT_SHA256
        ),
        "target_risk_fraction": GENERATION2C_TARGET_RISK_FRACTION,
        "strategy_hypothesis_ids": GENERATION2C_STRATEGY_IDS,
        "production_destination": GENERATION2C_PRODUCTION_OUTPUT_PATH,
    }
    for field_name, expected in exact.items():
        if getattr(authority, field_name) != expected:
            raise ValueError(f"{field_name} mismatch")


def _git_output(repository_root: Path, *arguments: str) -> str:
    completed = subprocess.run(
        ("git", *arguments),
        cwd=repository_root,
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip()


def _verify_repository_release_state(
    repository_root: Path,
    expected_branch: str,
) -> None:
    if not isinstance(repository_root, Path):
        raise TypeError("repository_root must be Path")
    if not isinstance(expected_branch, str):
        raise TypeError("expected_branch must be str")
    if _git_output(repository_root, "branch", "--show-current") != (
        expected_branch
    ):
        raise ValueError("repository branch mismatch")
    if _git_output(
        repository_root,
        "status",
        "--porcelain",
        "--untracked-files=all",
    ):
        raise ValueError("repository must be clean before production release")


def preflight_generation2c_production_release(
    *,
    authority: Generation2CProductionReleaseAuthority,
    repository_root: Path = Path("."),
) -> Generation2CProductionPreflightResult:
    """Verify release authority and destination without running production."""

    if type(authority) is not Generation2CProductionReleaseAuthority:
        raise TypeError("authority has wrong type")
    if not isinstance(repository_root, Path):
        raise TypeError("repository_root must be Path")

    _verify_release_authority(authority)
    _verify_repository_release_state(
        repository_root,
        authority.repository_branch,
    )

    source_authority = (
        load_generation2c_external_production_source_authority()
    )
    if source_authority.authority_identity != (
        authority.external_source_authority_identity
    ):
        raise ValueError("external source authority identity mismatch")
    verify_generation2c_external_production_source_authority(
        authority=source_authority,
        repository_root=repository_root,
    )

    _load_and_verify_generation2b_artifact(repository_root)

    destination = repository_root / authority.production_destination
    if destination.exists():
        raise ValueError("production destination already exists")

    return Generation2CProductionPreflightResult(
        authorized=True,
        production_destination=destination,
    )
