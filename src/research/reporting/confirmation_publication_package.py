from __future__ import annotations

from dataclasses import dataclass

import hashlib
import json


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


def compute_confirmation_publication_package_identity(
    *,
    release_package_identity: str,
    publication_chain_identity: str,
    artifact_identity: str,
    attestation_identity: str,
    result_identity: str,
) -> str:
    payload = {
        "artifact_identity": artifact_identity,
        "attestation_identity": attestation_identity,
        "confirmation_publication_package_contract_version": 1,
        "publication_chain_identity": publication_chain_identity,
        "release_package_identity": release_package_identity,
        "result_identity": result_identity,
    }

    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()

    return (
        "sha256:"
        + hashlib.sha256(encoded).hexdigest()
    )


@dataclass(frozen=True)
class ConfirmationPublicationPackage:
    release_package_identity: str
    publication_chain_identity: str
    artifact_identity: str
    attestation_identity: str
    result_identity: str

    package_identity: str

    def __init__(
        self,
        *,
        release_package_identity: str,
        publication_chain_identity: str,
        artifact_identity: str,
        attestation_identity: str,
        result_identity: str,
    ) -> None:
        for field_name, value in (
            (
                "release_package_identity",
                release_package_identity,
            ),
            (
                "publication_chain_identity",
                publication_chain_identity,
            ),
            (
                "artifact_identity",
                artifact_identity,
            ),
            (
                "attestation_identity",
                attestation_identity,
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

        identity = (
            compute_confirmation_publication_package_identity(
                release_package_identity=(
                    release_package_identity
                ),
                publication_chain_identity=(
                    publication_chain_identity
                ),
                artifact_identity=artifact_identity,
                attestation_identity=(
                    attestation_identity
                ),
                result_identity=result_identity,
            )
        )

        object.__setattr__(
            self,
            "release_package_identity",
            release_package_identity,
        )
        object.__setattr__(
            self,
            "publication_chain_identity",
            publication_chain_identity,
        )
        object.__setattr__(
            self,
            "artifact_identity",
            artifact_identity,
        )
        object.__setattr__(
            self,
            "attestation_identity",
            attestation_identity,
        )
        object.__setattr__(
            self,
            "result_identity",
            result_identity,
        )
        object.__setattr__(
            self,
            "package_identity",
            identity,
        )
