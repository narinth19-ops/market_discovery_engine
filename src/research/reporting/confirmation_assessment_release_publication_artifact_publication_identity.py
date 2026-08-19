from __future__ import annotations

import hashlib
import json

from src.research.reporting.confirmation_assessment_release_publication_artifact_publication_verifier import (
    ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier,
)


def compute_confirmation_assessment_release_publication_artifact_publication_identity(
    *,
    publication_identity: str,
) -> str:
    return (
        "sha256:"
        + hashlib.sha256(
            json.dumps(
                {
                    "publication_identity": publication_identity,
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



class ConfirmationAssessmentReleasePublicationArtifactPublicationIdentity:
    def __init__(
        self,
        *,
        publication: ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier | None = None,
        publication_identity: str | None = None,
    ) -> None:
        if publication is not None:
            if not isinstance(
                publication,
                ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier,
            ):
                raise TypeError(
                    "publication must be ConfirmationAssessmentReleasePublicationArtifactPublicationVerifier"
                )

            canonical_input = (
            publication.publication.package_verifier.package
            .artifact_attestation.attestation
            .artifact_identity.artifact_identity
        )

        elif publication_identity is not None:
            _require_sha256(
                publication_identity,
                "publication_identity",
            )

            canonical_input = publication_identity

        else:
            raise TypeError(
                "publication or publication_identity is required"
            )

        object.__setattr__(
            self,
            "publication",
            publication,
        )

        object.__setattr__(
            self,
            "publication_identity",
            compute_confirmation_assessment_release_publication_artifact_publication_identity(
                publication_identity=canonical_input,
            ),
        )

    def __setattr__(self, name: str, value: object) -> None:
        raise TypeError("immutable identity")
