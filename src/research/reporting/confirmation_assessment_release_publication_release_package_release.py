from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_attestation_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageAttestationVerifier,
)


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageRelease:
    release_package_attestation_verifier: (
        ConfirmationAssessmentReleasePublicationReleasePackageAttestationVerifier
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_attestation_verifier,
            ConfirmationAssessmentReleasePublicationReleasePackageAttestationVerifier,
        ):
            raise TypeError(
                "release_package_attestation_verifier must be ConfirmationAssessmentReleasePublicationReleasePackageAttestationVerifier"
            )

        object.__setattr__(
            self,
            "release_package_attestation_verifier",
            self.release_package_attestation_verifier,
        )
