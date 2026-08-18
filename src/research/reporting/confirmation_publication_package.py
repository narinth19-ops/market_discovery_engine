from __future__ import annotations

from dataclasses import dataclass

import hashlib
import json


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
