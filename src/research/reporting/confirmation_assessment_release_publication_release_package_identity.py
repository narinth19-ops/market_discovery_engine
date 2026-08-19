from __future__ import annotations

import hashlib
import json

from .confirmation_assessment_release_publication_release_package_verifier import (
    ConfirmationAssessmentReleasePublicationReleasePackageVerifier,
)


def compute_confirmation_assessment_release_publication_release_package_identity(
    *,
    release_package_identity: str,
) -> str:
    return (
        "sha256:"
        + hashlib.sha256(
            json.dumps(
                {
                    "release_package_identity": release_package_identity,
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


class ConfirmationAssessmentReleasePublicationReleasePackageIdentity:

    def __init__(
        self,
        *,
        release_package_verifier: ConfirmationAssessmentReleasePublicationReleasePackageVerifier | None = None,
        release_package_identity: str | None = None,
    ) -> None:

        if release_package_verifier is not None:
            if not isinstance(
                release_package_verifier,
                ConfirmationAssessmentReleasePublicationReleasePackageVerifier,
            ):
                raise TypeError(
                    "release_package_verifier must be ConfirmationAssessmentReleasePublicationReleasePackageVerifier"
                )

            if hasattr(
                release_package_verifier,
                "package",
            ):
                canonical_input = str(
                    release_package_verifier.package
                )
            else:
                canonical_input = (
                    release_package_verifier.__class__.__module__
                    + "."
                    + release_package_verifier.__class__.__qualname__
                )

        elif release_package_identity is not None:
            _require_sha256(
                release_package_identity,
                "release_package_identity",
            )

            canonical_input = release_package_identity

        else:
            raise TypeError(
                "release_package_verifier or release_package_identity is required"
            )

        object.__setattr__(
            self,
            "release_package_verifier",
            release_package_verifier,
        )

        object.__setattr__(
            self,
            "release_package_identity",
            compute_confirmation_assessment_release_publication_release_package_identity(
                release_package_identity=canonical_input,
            ),
        )

    def __setattr__(
        self,
        name: str,
        value: object,
    ) -> None:
        raise TypeError("immutable identity")
