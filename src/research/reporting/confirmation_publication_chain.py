from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_PUBLICATION_CHAIN_IDENTITY_CONTRACT_VERSION = 1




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

def compute_confirmation_publication_chain_identity(
    *,
    publication_bridge_identity: str,
    release_package_identity: str,
    release_chain_identity: str,
    release_identity: str,
    publication_identity: str,
    result_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_publication_chain_identity_contract_version": (
                CONFIRMATION_PUBLICATION_CHAIN_IDENTITY_CONTRACT_VERSION
            ),
            "publication_bridge_identity": (
                publication_bridge_identity
            ),
            "release_package_identity": (
                release_package_identity
            ),
            "release_chain_identity": (
                release_chain_identity
            ),
            "release_identity": (
                release_identity
            ),
            "publication_identity": (
                publication_identity
            ),
            "result_identity": (
                result_identity
            ),
        }
    )


@dataclass(frozen=True)
class ConfirmationPublicationChain:
    chain_identity: str
    publication_bridge_identity: str
    release_package_identity: str
    release_chain_identity: str
    release_identity: str
    publication_identity: str
    result_identity: str

    def __init__(
        self,
        *,
        publication_bridge_identity: str,
        release_package_identity: str,
        release_chain_identity: str,
        release_identity: str,
        publication_identity: str,
        result_identity: str,
    ) -> None:
        for field_name, value in (
            (
                "publication_bridge_identity",
                publication_bridge_identity,
            ),
            (
                "release_package_identity",
                release_package_identity,
            ),
            (
                "release_chain_identity",
                release_chain_identity,
            ),
            (
                "release_identity",
                release_identity,
            ),
            (
                "publication_identity",
                publication_identity,
            ),
            (
                "result_identity",
                result_identity,
            ),
        ):
            _require_sha256(
                value,
                field_name,
            )

        object.__setattr__(
            self,
            "publication_bridge_identity",
            publication_bridge_identity,
        )

        object.__setattr__(
            self,
            "release_package_identity",
            release_package_identity,
        )

        object.__setattr__(
            self,
            "release_chain_identity",
            release_chain_identity,
        )

        object.__setattr__(
            self,
            "release_identity",
            release_identity,
        )

        object.__setattr__(
            self,
            "publication_identity",
            publication_identity,
        )

        object.__setattr__(
            self,
            "result_identity",
            result_identity,
        )

        object.__setattr__(
            self,
            "chain_identity",
            compute_confirmation_publication_chain_identity(
                publication_bridge_identity=(
                    publication_bridge_identity
                ),
                release_package_identity=(
                    release_package_identity
                ),
                release_chain_identity=(
                    release_chain_identity
                ),
                release_identity=(
                    release_identity
                ),
                publication_identity=(
                    publication_identity
                ),
                result_identity=(
                    result_identity
                ),
            ),
        )
