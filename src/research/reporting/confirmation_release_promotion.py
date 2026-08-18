from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ConfirmationReleasePromotion:
    release_chain_identity: str

    def __init__(
        self,
        *,
        release_chain_identity: str,
    ) -> None:
        if not isinstance(
            release_chain_identity,
            str,
        ):
            raise TypeError(
                "release_chain_identity must be str"
            )

        object.__setattr__(
            self,
            "release_chain_identity",
            release_chain_identity,
        )

    def promote(self) -> str:
        return self.release_chain_identity
