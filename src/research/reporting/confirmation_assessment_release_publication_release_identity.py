from __future__ import annotations

import hashlib
import json

from .confirmation_assessment_release_publication_release import (
    ConfirmationAssessmentReleasePublicationRelease,
)


def compute_confirmation_assessment_release_publication_release_identity(
    *,
    release_identity: str,
) -> str:
    return (
        "sha256:"
        + hashlib.sha256(
            json.dumps(
                {
                    "release_identity": release_identity,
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


class ConfirmationAssessmentReleasePublicationReleaseIdentity:
    def __init__(
        self,
        *,
        release: ConfirmationAssessmentReleasePublicationRelease | None = None,
        release_identity: str | None = None,
    ) -> None:
        if release is not None:
            if not isinstance(
                release,
                ConfirmationAssessmentReleasePublicationRelease,
            ):
                raise TypeError(
                    "release must be ConfirmationAssessmentReleasePublicationRelease"
                )

            attestation_verifier = getattr(
                release,
                "attestation_verifier",
                None,
            )

            if (
                attestation_verifier is not None
                and hasattr(
                    attestation_verifier,
                    "publication_attestation",
                )
            ):
                canonical_input = (
                    attestation_verifier
                    .publication_attestation
                    .publication
                    .artifact_release
                    .finalization
                    .promotion
                    .promotion
                    .execution
                    .execution
                    .authority
                    .release_chain_identity
                )
                _require_sha256(
                    canonical_input,
                    "release_chain_identity",
                )

            elif attestation_verifier is not None:
                canonical_input = (
                    attestation_verifier.__class__.__module__
                    + "."
                    + attestation_verifier.__class__.__qualname__
                )

            else:
                canonical_input = (
                    release.__class__.__module__
                    + "."
                    + release.__class__.__qualname__
                )

        elif release_identity is not None:
            _require_sha256(
                release_identity,
                "release_identity",
            )

            canonical_input = release_identity

        else:
            raise TypeError(
                "release or release_identity is required"
            )

        object.__setattr__(
            self,
            "release",
            release,
        )

        object.__setattr__(
            self,
            "release_identity",
            compute_confirmation_assessment_release_publication_release_identity(
                release_identity=canonical_input,
            ),
        )

    def __setattr__(
        self,
        name: str,
        value: object,
    ) -> None:
        raise TypeError("immutable identity")
