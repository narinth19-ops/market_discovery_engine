from __future__ import annotations

from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package import (
    ConfirmationAssessmentReleasePublicationReleasePackage,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageVerifier:
    release_package: ConfirmationAssessmentReleasePublicationReleasePackage

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package,
            ConfirmationAssessmentReleasePublicationReleasePackage,
        ):
            raise TypeError(
                "release_package must be ConfirmationAssessmentReleasePublicationReleasePackage"
            )

        object.__setattr__(
            self,
            "release_package",
            self.release_package,
        )
