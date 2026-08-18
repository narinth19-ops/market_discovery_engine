from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity:
    release_package_release_verifier: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_verifier,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier,
        ):
            raise TypeError(
                "release_package_release_verifier must be ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier"
            )

        object.__setattr__(
            self,
            "release_package_release_verifier",
            self.release_package_release_verifier,
        )
