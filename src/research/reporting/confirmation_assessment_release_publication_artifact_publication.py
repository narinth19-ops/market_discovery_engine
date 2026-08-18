from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_publication_artifact_package_verifier import (
    ConfirmationAssessmentReleasePublicationArtifactPackageVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactPublication:
    package_verifier: ConfirmationAssessmentReleasePublicationArtifactPackageVerifier

    def __init__(
        self,
        *,
        package_verifier: ConfirmationAssessmentReleasePublicationArtifactPackageVerifier,
    ) -> None:
        if not isinstance(
            package_verifier,
            ConfirmationAssessmentReleasePublicationArtifactPackageVerifier,
        ):
            raise TypeError(
                "package_verifier must be ConfirmationAssessmentReleasePublicationArtifactPackageVerifier"
            )

        object.__setattr__(
            self,
            "package_verifier",
            package_verifier,
        )
