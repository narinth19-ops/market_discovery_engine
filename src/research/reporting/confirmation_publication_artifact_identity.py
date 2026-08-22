from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_PUBLICATION_ARTIFACT_IDENTITY_CONTRACT_VERSION = 1


def _require_artifacts(
    artifacts: dict[str, bytes],
) -> None:
    if not isinstance(artifacts, dict):
        raise TypeError(
            "artifacts must be dict"
        )

    if not artifacts:
        raise ValueError(
            "artifacts must not be empty"
        )

    for name, payload in artifacts.items():
        if not isinstance(name, str):
            raise TypeError(
                "artifact name must be str"
            )

        if not isinstance(payload, bytes):
            raise TypeError(
                "artifact payload must be bytes"
            )


def compute_confirmation_publication_artifact_identity(
    *,
    artifacts: dict[str, bytes],
) -> str:
    _require_artifacts(artifacts)

    canonical_artifacts = {
        name: payload.hex()
        for name, payload in sorted(
            artifacts.items()
        )
    }

    return compute_research_run_id(
        {
            "confirmation_publication_artifact_identity_contract_version": (
                CONFIRMATION_PUBLICATION_ARTIFACT_IDENTITY_CONTRACT_VERSION
            ),
            "artifacts": canonical_artifacts,
        }
    )


@dataclass(frozen=True)
class ConfirmationPublicationArtifactIdentity:
    artifacts: dict[str, bytes]
    artifact_identity: str

    def __init__(
        self,
        *,
        artifacts: dict[str, bytes],
    ) -> None:
        identity = (
            compute_confirmation_publication_artifact_identity(
                artifacts=artifacts,
            )
        )

        object.__setattr__(
            self,
            "artifacts",
            dict(artifacts),
        )

        object.__setattr__(
            self,
            "artifact_identity",
            identity,
        )
