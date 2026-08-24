from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_publication_attestation_exists() -> None:
    from src.research.strategy.phase3b_publication_attestation import (
        Phase3BPublicationAttestation,
    )

    assert is_dataclass(
        Phase3BPublicationAttestation
    )


def test_phase3b_publication_attestation_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_publication_attestation import (
        Phase3BPublicationAttestation,
    )

    assert (
        Phase3BPublicationAttestation
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase3BPublicationAttestation
        )
    }

    assert names == {
        "publication_package_identity",
        "attestation_identity",
    }


def test_phase3b_publication_attestation_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_publication_attestation import (
        Phase3BPublicationAttestation,
    )

    try:
        Phase3BPublicationAttestation(
            publication_package_identity="",
            attestation_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_publication_attestation_preserves_publication_package_boundary() -> None:
    from src.research.strategy.phase3b_publication_attestation import (
        Phase3BPublicationAttestation,
    )

    obj = Phase3BPublicationAttestation(
        publication_package_identity=(
            "sha256:"
            + "a" * 64
        ),
        attestation_identity=(
            "sha256:"
            + "b" * 64
        ),
    )

    assert obj.publication_package_identity.startswith(
        "sha256:"
    )

    assert obj.attestation_identity.startswith(
        "sha256:"
    )
