from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_release_authority import (
    ConfirmationReleaseAuthority,
)

from src.research.reporting.confirmation_release_authority_verifier import (
    verify_confirmation_release_authority_identity,
)


@dataclass(frozen=True)
class ConfirmationReleaseExecution:
    authority: ConfirmationReleaseAuthority

    def __init__(
        self,
        *,
        authority: ConfirmationReleaseAuthority,
    ) -> None:
        if not isinstance(
            authority,
            ConfirmationReleaseAuthority,
        ):
            raise TypeError(
                "authority must be ConfirmationReleaseAuthority"
            )

        verify_confirmation_release_authority_identity(
            authority_identity=(
                authority.authority_identity
            ),
            publication_chain_identity=(
                authority.publication_chain_identity
            ),
            release_chain_identity=(
                authority.release_chain_identity
            ),
            publication_package_identity=(
                authority.publication_package_identity
            ),
        )

        object.__setattr__(
            self,
            "authority",
            authority,
        )
