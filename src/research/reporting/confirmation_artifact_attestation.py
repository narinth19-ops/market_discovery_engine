from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_ARTIFACT_ATTESTATION_CONTRACT_VERSION = 1


def _require_sha256(
    value: str,
    field_name: str,
) -> None:
    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must be sha256 identity"
        )

    digest = value.removeprefix("sha256:")

    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(
            character not in "0123456789abcdef"
            for character in digest
        )
    ):
        raise ValueError(
            f"{field_name} must be sha256:<64 lowercase hex>"
        )


def compute_confirmation_artifact_attestation_identity(
    *,
    artifact_identity: str,
    publication_artifact_bridge_identity: str,
    publication_chain_identity: str,
    release_identity: str,
    result_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_artifact_attestation_contract_version": (
                CONFIRMATION_ARTIFACT_ATTESTATION_CONTRACT_VERSION
            ),
            "artifact_identity": artifact_identity,
            "publication_artifact_bridge_identity": (
                publication_artifact_bridge_identity
            ),
            "publication_chain_identity": publication_chain_identity,
            "release_identity": release_identity,
            "result_identity": result_identity,
        }
    )


@dataclass(frozen=True)
class ConfirmationArtifactAttestation:
    attestation_identity: str
    artifact_identity: str
    publication_artifact_bridge_identity: str
    publication_chain_identity: str
    release_identity: str
    result_identity: str

    def __init__(
        self,
        *,
        artifact_identity: str,
        publication_artifact_bridge_identity: str,
        publication_chain_identity: str,
        release_identity: str,
        result_identity: str,
    ) -> None:
        for field_name, value in (
            (
                "artifact_identity",
                artifact_identity,
            ),
            (
                "publication_artifact_bridge_identity",
                publication_artifact_bridge_identity,
            ),
            (
                "publication_chain_identity",
                publication_chain_identity,
            ),
            (
                "release_identity",
                release_identity,
            ),
            (
                "result_identity",
                result_identity,
            ),
        ):
            _require_sha256(
                value,
                field_name,
            )

        object.__setattr__(
            self,
            "artifact_identity",
            artifact_identity,
        )

        object.__setattr__(
            self,
            "publication_artifact_bridge_identity",
            publication_artifact_bridge_identity,
        )

        object.__setattr__(
            self,
            "publication_chain_identity",
            publication_chain_identity,
        )

        object.__setattr__(
            self,
            "release_identity",
            release_identity,
        )

        object.__setattr__(
            self,
            "result_identity",
            result_identity,
        )

        object.__setattr__(
            self,
            "attestation_identity",
            compute_confirmation_artifact_attestation_identity(
                artifact_identity=artifact_identity,
                publication_artifact_bridge_identity=(
                    publication_artifact_bridge_identity
                ),
                publication_chain_identity=(
                    publication_chain_identity
                ),
                release_identity=release_identity,
                result_identity=result_identity,
            ),
        )
