from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release import (
    ConfirmationAssessmentReleasePublicationReleasePackageRelease,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier:
    release_package_release: (
        ConfirmationAssessmentReleasePublicationReleasePackageRelease
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release,
            ConfirmationAssessmentReleasePublicationReleasePackageRelease,
        ):
            raise TypeError(
                "release_package_release must be ConfirmationAssessmentReleasePublicationReleasePackageRelease"
            )

        object.__setattr__(
            self,
            "release_package_release",
            self.release_package_release,
        )
