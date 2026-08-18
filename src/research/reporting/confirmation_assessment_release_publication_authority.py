from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationAuthority:
    release_chain_identity: str
    assessment_release_publication_chain_identity: str

    def __init__(
        self,
        *,
        release_chain_identity: str,
        assessment_release_publication_chain_identity: str,
    ) -> None:
        if not isinstance(
            release_chain_identity,
            str,
        ):
            raise TypeError(
                "release_chain_identity must be str"
            )

        if not isinstance(
            assessment_release_publication_chain_identity,
            str,
        ):
            raise TypeError(
                "assessment_release_publication_chain_identity must be str"
            )

        object.__setattr__(
            self,
            "release_chain_identity",
            release_chain_identity,
        )

        object.__setattr__(
            self,
            "assessment_release_publication_chain_identity",
            assessment_release_publication_chain_identity,
        )
