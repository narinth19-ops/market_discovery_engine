from __future__ import annotations

from pathlib import Path

from src.research.reporting.confirmation_publication_authority import (
    ConfirmationPublicationAuthority,
)

from src.research.reporting.confirmation_publication_authority_verifier import (
    verify_confirmation_publication_authority_identity,
)


class ConfirmationPublicationOrchestrator:
    def __init__(
        self,
        *,
        authority: ConfirmationPublicationAuthority,
        output_dir: Path,
    ) -> None:
        if not isinstance(
            authority,
            ConfirmationPublicationAuthority,
        ):
            raise ValueError(
                "invalid confirmation publication authority"
            )

        verify_confirmation_publication_authority_identity(
            authority_identity=(
                authority.authority_identity
            ),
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

        self.authority = authority
        self.output_dir = Path(output_dir)
