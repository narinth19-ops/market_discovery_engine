"""Authorized one-attempt production execution adapter for Generation-2C."""

from __future__ import annotations

import json
import os
from pathlib import Path

from .generation2c_execution_control_source_authority import (
    load_generation2c_execution_control_source_authority,
    verify_generation2c_execution_control_source_authority,
)
from .generation2c_one_time_production_execution_authorization import (
    GENERATION2C_MAXIMUM_AUTHORIZED_EXECUTION_COUNT,
    GENERATION2C_ONE_TIME_EXECUTION_AUTHORIZATION_NAMESPACE,
    Generation2COneTimeProductionExecutionAuthorization,
    compute_generation2c_one_time_execution_authorization_identity,
)
from .generation2c_production_invocation import (
    invoke_generation2c_production,
)
from .generation2c_production_release_preflight_authority import (
    Generation2CProductionReleaseAuthority,
    preflight_generation2c_production_release,
)


GENERATION2C_EXECUTION_CLAIM_NAMESPACE = (
    "MDE_GENERATION2C_AUTHORIZED_EXECUTION_CLAIM_V1"
)

GENERATION2C_EXECUTION_CLAIM_PATH = Path(
    "results/strategy_research/generation_2c/"
    "portfolio_feasibility_execution_claim.json"
)


def _verify_authorization_identity(
    authority: Generation2COneTimeProductionExecutionAuthorization,
) -> None:
    observed = (
        compute_generation2c_one_time_execution_authorization_identity(
            authorization_namespace=authority.authorization_namespace,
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
            maximum_execution_count=authority.maximum_execution_count,
        )
    )

    if authority.authorization_identity != observed:
        raise ValueError("authorization identity mismatch")

    if authority.authorization_namespace != (
        GENERATION2C_ONE_TIME_EXECUTION_AUTHORIZATION_NAMESPACE
    ):
        raise ValueError("authorization namespace mismatch")

    if authority.maximum_execution_count != (
        GENERATION2C_MAXIMUM_AUTHORIZED_EXECUTION_COUNT
    ):
        raise ValueError("maximum execution count mismatch")


def _release_authority_from_execution_authorization(
    authority: Generation2COneTimeProductionExecutionAuthorization,
) -> Generation2CProductionReleaseAuthority:
    return Generation2CProductionReleaseAuthority(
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
    )


def _claim_document(
    authority: Generation2COneTimeProductionExecutionAuthorization,
) -> dict[str, object]:
    return {
        "authorization_identity": authority.authorization_identity,
        "claim_namespace": GENERATION2C_EXECUTION_CLAIM_NAMESPACE,
        "execution_count": 1,
        "production_destination": (
            authority.production_destination.as_posix()
        ),
    }


def _create_execution_claim(
    *,
    authority: Generation2COneTimeProductionExecutionAuthorization,
    repository_root: Path,
) -> Path:
    claim_path = repository_root / GENERATION2C_EXECUTION_CLAIM_PATH
    claim_path.parent.mkdir(parents=True, exist_ok=True)

    canonical = json.dumps(
        _claim_document(authority),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    fd = os.open(
        claim_path,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL,
        0o644,
    )

    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(canonical)
            stream.flush()
            os.fsync(stream.fileno())
    except BaseException:
        # The exclusive claim intentionally remains consumed if creation
        # reached the filesystem. A failed attempt must never be retried
        # under the same one-time authorization.
        raise

    return claim_path


def execute_generation2c_authorized_production(
    authorization: Generation2COneTimeProductionExecutionAuthorization,
    repository_root: Path = Path("."),
):
    """Consume one authorization atomically, then enter canonical invocation."""

    if type(authorization) is not (
        Generation2COneTimeProductionExecutionAuthorization
    ):
        raise TypeError("authorization has wrong type")

    if not isinstance(repository_root, Path):
        raise TypeError("repository_root must be Path")

    _verify_authorization_identity(authorization)

    control_source_authority = (
        load_generation2c_execution_control_source_authority()
    )
    verify_generation2c_execution_control_source_authority(
        authority=control_source_authority,
        repository_root=repository_root,
    )

    release_authority = _release_authority_from_execution_authorization(
        authorization
    )

    preflight_result = preflight_generation2c_production_release(
        authority=release_authority,
        repository_root=repository_root,
    )

    expected_destination = (
        repository_root / authorization.production_destination
    )
    if preflight_result.production_destination != expected_destination:
        raise ValueError("preflight production destination mismatch")

    _create_execution_claim(
        authority=authorization,
        repository_root=repository_root,
    )

    return invoke_generation2c_production(
        generation2b_semantic_identity=(
            authorization.generation2b_semantic_identity
        ),
        generation2b_artifact_identity=(
            authorization.generation2b_artifact_identity
        ),
        target_risk_fraction=authorization.target_risk_fraction,
        strategy_hypothesis_ids=authorization.strategy_hypothesis_ids,
        repository_root=repository_root,
    )
