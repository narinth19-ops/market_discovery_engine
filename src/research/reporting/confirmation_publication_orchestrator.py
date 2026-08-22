from __future__ import annotations

from pathlib import Path

from src.research.reporting.confirmation_publication_authority import (
    ConfirmationPublicationAuthority,
)

from src.research.reporting.confirmation_publication_authority_verifier import (
    verify_confirmation_publication_authority_identity,
)

from src.research.reporting.confirmation_publication_promotion import (
    ConfirmationPublicationPromotion,
)
from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)
from src.research.reporting.confirmation_release_package_verifier import (
    verify_confirmation_release_package_identity,
)


class ConfirmationPublicationOrchestrator:
    def __init__(
        self,
        *,
        authority: ConfirmationPublicationAuthority,
        output_dir: Path,
        promotion: ConfirmationPublicationPromotion | None = None,
    ) -> None:
        if not isinstance(
            authority,
            ConfirmationPublicationAuthority,
        ):
            raise ValueError(
                "invalid confirmation publication authority"
            )

        verify_confirmation_publication_authority_identity(
            authority_identity=authority.authority_identity,
            publication_package_identity=(
                authority.publication_package_identity
            ),
            publication_chain_identity=(
                authority.publication_chain_identity
            ),
            artifact_attestation_identity=(
                authority.artifact_attestation_identity
            ),
        )

        if promotion is not None and not isinstance(
            promotion,
            ConfirmationPublicationPromotion,
        ):
            raise TypeError(
                "promotion must be ConfirmationPublicationPromotion"
            )

        self.authority = authority
        self.output_dir = Path(output_dir)
        self.promotion = promotion

    def publish(
        self,
        *,
        package: ConfirmationReleasePackage,
    ):
        if self.promotion is None:
            raise ValueError(
                "confirmation publication promotion is required"
            )

        if not isinstance(
            package,
            ConfirmationReleasePackage,
        ):
            raise TypeError(
                "package must be ConfirmationReleasePackage"
            )

        verify_confirmation_publication_authority_identity(
            authority_identity=self.authority.authority_identity,
            publication_package_identity=(
                self.authority.publication_package_identity
            ),
            publication_chain_identity=(
                self.authority.publication_chain_identity
            ),
            artifact_attestation_identity=(
                self.authority.artifact_attestation_identity
            ),
        )

        verify_confirmation_release_package_identity(
            package_identity=package.package_identity,
            release_execution_bridge_identity=(
                package.release_execution_bridge_identity
            ),
            release_identity=package.release_identity,
            release_attestation_identity=(
                package.release_attestation_identity
            ),
            publication_identity=package.publication_identity,
            result_identity=package.result_identity,
        )

        return self.promotion.promote(
            package=package,
        )
