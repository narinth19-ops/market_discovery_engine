from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_ASSESSMENT_RELEASE_PUBLICATION_CHAIN_IDENTITY_CONTRACT_VERSION = 1


def compute_confirmation_assessment_release_publication_chain_identity(
    *,
    assessment_release_chain_identity: str,
    publication_identity: str,
    release_attestation_identity: str,
    result_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_assessment_release_publication_chain_identity_contract_version": (
                CONFIRMATION_ASSESSMENT_RELEASE_PUBLICATION_CHAIN_IDENTITY_CONTRACT_VERSION
            ),
            "assessment_release_chain_identity": assessment_release_chain_identity,
            "publication_identity": publication_identity,
            "release_attestation_identity": release_attestation_identity,
            "result_identity": result_identity,
        }
    )


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationChain:
    assessment_release_chain_identity: str
    publication_identity: str
    release_attestation_identity: str
    result_identity: str
    chain_identity: str

    def __init__(
        self,
        *,
        assessment_release_chain_identity: str,
        publication_identity: str,
        release_attestation_identity: str,
        result_identity: str,
    ) -> None:
        if not isinstance(
            assessment_release_chain_identity,
            str,
        ):
            raise TypeError(
                "assessment_release_chain_identity must be str"
            )

        if not isinstance(
            publication_identity,
            str,
        ):
            raise TypeError(
                "publication_identity must be str"
            )

        if not isinstance(
            release_attestation_identity,
            str,
        ):
            raise TypeError(
                "release_attestation_identity must be str"
            )

        if not isinstance(
            result_identity,
            str,
        ):
            raise TypeError(
                "result_identity must be str"
            )

        object.__setattr__(
            self,
            "assessment_release_chain_identity",
            assessment_release_chain_identity,
        )

        object.__setattr__(
            self,
            "publication_identity",
            publication_identity,
        )

        object.__setattr__(
            self,
            "release_attestation_identity",
            release_attestation_identity,
        )

        object.__setattr__(
            self,
            "result_identity",
            result_identity,
        )

        object.__setattr__(
            self,
            "chain_identity",
            compute_confirmation_assessment_release_publication_chain_identity(
                assessment_release_chain_identity=assessment_release_chain_identity,
                publication_identity=publication_identity,
                release_attestation_identity=release_attestation_identity,
                result_identity=result_identity,
            ),
        )
