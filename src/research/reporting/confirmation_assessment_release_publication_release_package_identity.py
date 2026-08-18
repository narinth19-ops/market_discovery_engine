from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_publication_release_package_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageIdentity:
    release_package_verifier: ConfirmationAssessmentReleasePublicationReleasePackageVerifier

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_verifier,
            ConfirmationAssessmentReleasePublicationReleasePackageVerifier,
        ):
            raise TypeError(
                "release_package_verifier must be ConfirmationAssessmentReleasePublicationReleasePackageVerifier"
            )

        object.__setattr__(
            self,
            "release_package_verifier",
            self.release_package_verifier,
        )
