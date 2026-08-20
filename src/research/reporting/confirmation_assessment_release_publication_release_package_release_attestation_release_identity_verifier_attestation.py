from __future__ import annotations

import re
from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_release_identity_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier,
)


_SHA256_PATTERN = re.compile(r"^sha256:[0-9a-f]{64}$")


@dataclass(frozen=True)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifierAttestation:
    release_package_release_attestation_release_identity_verifier: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier
    )

    def __post_init__(self) -> None:
        if not isinstance(
            self.release_package_release_attestation_release_identity_verifier,
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier,
        ):
            raise TypeError(
                "release_package_release_attestation_release_identity_verifier must be "
                "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentityVerifier"
            )

        identity_carrier = getattr(
            self.release_package_release_attestation_release_identity_verifier,
            "release_package_release_attestation_release_identity",
            None,
        )
        identity = getattr(
            identity_carrier,
            "release_package_release_attestation_release_identity",
            None,
        )
        if identity is not None and (
            not isinstance(identity, str)
            or not _SHA256_PATTERN.fullmatch(identity)
        ):
            raise ValueError(
                "nested release_package_release_attestation_release_identity "
                "must be sha256:<64 lowercase hex>"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_identity_verifier",
            self.release_package_release_attestation_release_identity_verifier,
        )
