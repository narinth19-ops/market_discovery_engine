from __future__ import annotations

from dataclasses import dataclass

from src.research.reporting.confirmation_release_authority import (
    ConfirmationReleaseAuthority,
)

from src.research.reporting.confirmation_release_promotion import (
    ConfirmationReleasePromotion,
)

from src.research.reporting.confirmation_release_execution_bridge import (
    ConfirmationReleaseExecutionBridge,
)

from src.research.reporting.confirmation_release_authority_verifier import (
    verify_confirmation_release_authority_identity,
)


@dataclass(frozen=True)
class ConfirmationReleaseExecution:
    bridge: ConfirmationReleaseExecutionBridge | None
    authority: ConfirmationReleaseAuthority
    promotion: ConfirmationReleasePromotion

    def __init__(
        self,
        *,
        bridge: ConfirmationReleaseExecutionBridge | None = None,
        authority: ConfirmationReleaseAuthority,
        promotion: ConfirmationReleasePromotion,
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

        if not isinstance(
            promotion,
            ConfirmationReleasePromotion,
        ):
            raise TypeError(
                "promotion must be ConfirmationReleasePromotion"
            )

        object.__setattr__(
            self,
            "bridge",
            bridge,
        )

        object.__setattr__(
            self,
            "authority",
            authority,
        )

        object.__setattr__(
            self,
            "promotion",
            promotion,
        )

    def execute(self) -> str:
        return self.promotion.promote()
