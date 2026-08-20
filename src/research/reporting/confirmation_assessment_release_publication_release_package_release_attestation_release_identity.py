from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass

from .confirmation_assessment_release_publication_release_package_release_attestation_release_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier,
)


_SHA256_PATTERN = re.compile(r"^sha256:[0-9a-f]{64}$")


def compute_confirmation_assessment_release_publication_release_package_release_attestation_release_identity(
    *,
    release_package_release_attestation_release_identity: str,
) -> str:
    canonical_payload = {
        "contract_version": 1,
        "release_package_release_attestation_release_identity": (
            release_package_release_attestation_release_identity
        ),
    }

    canonical_bytes = json.dumps(
        canonical_payload,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(canonical_bytes).hexdigest()


@dataclass(frozen=True, init=False)
class ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseIdentity:
    release_package_release_attestation_release_verifier: (
        ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier
        | None
    )
    release_package_release_attestation_release_identity: str

    def __init__(
        self,
        *,
        release_package_release_attestation_release_verifier: (
            ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier
            | None
        ) = None,
        release_package_release_attestation_release_identity: str | None = None,
    ) -> None:

        if release_package_release_attestation_release_verifier is not None:
            if not isinstance(
                release_package_release_attestation_release_verifier,
                ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier,
            ):
                raise TypeError(
                    "release_package_release_attestation_release_verifier must be "
                    "ConfirmationAssessmentReleasePublicationReleasePackageReleaseAttestationReleaseVerifier"
                )

            release = getattr(
                release_package_release_attestation_release_verifier,
                "release_package_release_attestation_release",
                None,
            )
            identity_verifier = getattr(
                release,
                "release_package_release_attestation_identity_verifier",
                None,
            )
            attestation_identity = getattr(
                identity_verifier,
                "release_package_release_attestation_identity",
                None,
            )

            if hasattr(
                attestation_identity,
                "release_package_release_attestation_identity",
            ):
                canonical_input = (
                    attestation_identity
                    .release_package_release_attestation_identity
                )
                if not isinstance(
                    canonical_input,
                    str,
                ) or not _SHA256_PATTERN.fullmatch(canonical_input):
                    raise ValueError(
                        "nested release_package_release_attestation_identity "
                        "must be sha256:<64 lowercase hex>"
                    )
            else:
                canonical_input = (
                    release_package_release_attestation_release_verifier
                    .__class__
                    .__name__
                )

        elif release_package_release_attestation_release_identity is not None:
            if not _SHA256_PATTERN.match(
                release_package_release_attestation_release_identity
            ):
                raise ValueError(
                    "release_package_release_attestation_release_identity must be sha256:<64 lowercase hex>"
                )

            canonical_input = release_package_release_attestation_release_identity

        else:
            raise TypeError(
                "release_package_release_attestation_release_verifier or "
                "release_package_release_attestation_release_identity is required"
            )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_verifier",
            release_package_release_attestation_release_verifier,
        )

        object.__setattr__(
            self,
            "release_package_release_attestation_release_identity",
            compute_confirmation_assessment_release_publication_release_package_release_attestation_release_identity(
                release_package_release_attestation_release_identity=canonical_input,
            ),
        )
