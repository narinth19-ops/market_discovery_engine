from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_assessment_release_publication_artifact_package import (
    ConfirmationAssessmentReleasePublicationArtifactPackage,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationArtifactPackageVerifier:
    package: ConfirmationAssessmentReleasePublicationArtifactPackage

    def __init__(
        self,
        *,
        package: ConfirmationAssessmentReleasePublicationArtifactPackage,
    ) -> None:
        if not isinstance(
            package,
            ConfirmationAssessmentReleasePublicationArtifactPackage,
        ):
            raise TypeError(
                "package must be ConfirmationAssessmentReleasePublicationArtifactPackage"
            )

        object.__setattr__(
            self,
            "package",
            package,
        )
