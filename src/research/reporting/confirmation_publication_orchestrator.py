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

    def publish(self):
        if self.promotion is None:
            raise ValueError(
                "confirmation publication promotion is required"
            )

        return self.promotion.promote()
