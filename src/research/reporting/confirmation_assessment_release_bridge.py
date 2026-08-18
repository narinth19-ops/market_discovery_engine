from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_ASSESSMENT_RELEASE_BRIDGE_IDENTITY_CONTRACT_VERSION = 1


def compute_confirmation_assessment_release_bridge_identity(
    *,
    assessment_release_identity: str,
    release_attestation_identity: str,
    publication_identity: str,
    result_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_assessment_release_bridge_identity_contract_version": (
                CONFIRMATION_ASSESSMENT_RELEASE_BRIDGE_IDENTITY_CONTRACT_VERSION
            ),
            "assessment_release_identity": (
                assessment_release_identity
            ),
            "release_attestation_identity": (
                release_attestation_identity
            ),
            "publication_identity": publication_identity,
            "result_identity": result_identity,
        }
    )


@dataclass(frozen=True)
class ConfirmationAssessmentReleaseBridge:
    bridge_identity: str
    assessment_release_identity: str
    release_attestation_identity: str
    publication_identity: str
    result_identity: str

    def __init__(
        self,
        *,
        assessment_release_identity: str,
        release_attestation_identity: str,
        publication_identity: str,
        result_identity: str,
    ) -> None:
        object.__setattr__(
            self,
            "assessment_release_identity",
            assessment_release_identity,
        )

        object.__setattr__(
            self,
            "release_attestation_identity",
            release_attestation_identity,
        )

        object.__setattr__(
            self,
            "publication_identity",
            publication_identity,
        )

        object.__setattr__(
            self,
            "result_identity",
            result_identity,
        )

        object.__setattr__(
            self,
            "bridge_identity",
            compute_confirmation_assessment_release_bridge_identity(
                assessment_release_identity=(
                    assessment_release_identity
                ),
                release_attestation_identity=(
                    release_attestation_identity
                ),
                publication_identity=publication_identity,
                result_identity=result_identity,
            ),
        )
