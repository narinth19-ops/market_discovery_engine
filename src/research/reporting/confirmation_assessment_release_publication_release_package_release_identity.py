from __future__ import annotations

import hashlib
import json

from .confirmation_assessment_release_publication_release_package_release_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier,
)


def compute_confirmation_assessment_release_publication_release_package_release_identity(
    *,
    release_package_release_identity: str,
) -> str:
    return (
        "sha256:"
        + hashlib.sha256(
            json.dumps(
                {
                    "release_package_release_identity": release_package_release_identity,
                },
                sort_keys=True,
            ).encode()
        ).hexdigest()
    )


def _require_sha256(
    value: str,
    field_name: str,
) -> None:
    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must be sha256 identity"
        )

    digest = value.removeprefix("sha256:")

    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(
            character not in "0123456789abcdef"
            for character in digest
        )
    ):
        raise ValueError(
            f"{field_name} must be sha256:<64 lowercase hex>"
        )


class ConfirmationAssessmentReleasePublicationReleasePackageReleaseIdentity:

    def __init__(
        self,
        *,
        release_package_release_verifier: ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier | None = None,
        release_package_release_identity: str | None = None,
    ) -> None:

        if release_package_release_verifier is not None:
            if not isinstance(
                release_package_release_verifier,
                ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier,
            ):
                raise TypeError(
                    "release_package_release_verifier must be ConfirmationAssessmentReleasePublicationReleasePackageReleaseVerifier"
                )

            release = getattr(
                release_package_release_verifier,
                "release_package_release",
                None,
            )
            attestation_verifier = getattr(
                release,
                "release_package_attestation_verifier",
                None,
            )
            attestation = getattr(
                attestation_verifier,
                "release_package_attestation",
                None,
            )
            package_identity = getattr(
                attestation,
                "release_package_identity",
                None,
            )

            if hasattr(package_identity, "release_package_identity"):
                canonical_input = (
                    package_identity.release_package_identity
                )
                _require_sha256(
                    canonical_input,
                    "release_package_identity",
                )
            else:
                canonical_input = (
                    release_package_release_verifier.__class__.__module__
                    + "."
                    + release_package_release_verifier.__class__.__qualname__
                )

        elif release_package_release_identity is not None:
            _require_sha256(
                release_package_release_identity,
                "release_package_release_identity",
            )

            canonical_input = release_package_release_identity

        else:
            raise TypeError(
                "release_package_release_verifier or release_package_release_identity is required"
            )

        object.__setattr__(
            self,
            "release_package_release_verifier",
            release_package_release_verifier,
        )

        object.__setattr__(
            self,
            "release_package_release_identity",
            compute_confirmation_assessment_release_publication_release_package_release_identity(
                release_package_release_identity=canonical_input,
            ),
        )

    def __setattr__(
        self,
        name: str,
        value: object,
    ) -> None:
        raise TypeError("immutable identity")
