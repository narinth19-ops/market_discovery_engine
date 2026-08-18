from __future__ import annotations

from src.research.reporting.confirmation_publication_package import (
    ConfirmationPublicationPackage,
    compute_confirmation_publication_package_identity,
)


def verify_confirmation_publication_package_identity(
    value: ConfirmationPublicationPackage,
) -> ConfirmationPublicationPackage:
    if not isinstance(
        value,
        ConfirmationPublicationPackage,
    ):
        raise ValueError(
            "invalid confirmation publication package"
        )

    expected = (
        compute_confirmation_publication_package_identity(
            release_package_identity=(
                value.release_package_identity
            ),
            publication_chain_identity=(
                value.publication_chain_identity
            ),
            artifact_identity=(
                value.artifact_identity
            ),
            attestation_identity=(
                value.attestation_identity
            ),
            result_identity=(
                value.result_identity
            ),
        )
    )

    if value.package_identity != expected:
        raise ValueError(
            "confirmation publication package identity mismatch"
        )

    return value
