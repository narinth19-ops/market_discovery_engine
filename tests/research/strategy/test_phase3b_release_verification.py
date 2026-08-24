from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_release_verification_exists() -> None:
    from src.research.strategy.phase3b_release_verification import (
        Phase3BReleaseVerification,
    )

    assert is_dataclass(
        Phase3BReleaseVerification
    )


def test_phase3b_release_verification_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_release_verification import (
        Phase3BReleaseVerification,
    )

    assert (
        Phase3BReleaseVerification
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase3BReleaseVerification
        )
    }

    assert names == {
        "publication_attestation_identity",
        "release_verification_identity",
    }


def test_phase3b_release_verification_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_release_verification import (
        Phase3BReleaseVerification,
    )

    try:
        Phase3BReleaseVerification(
            publication_attestation_identity="",
            release_verification_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_release_verification_preserves_attestation_boundary() -> None:
    from src.research.strategy.phase3b_release_verification import (
        Phase3BReleaseVerification,
    )

    obj = Phase3BReleaseVerification(
        publication_attestation_identity=(
            "sha256:"
            + "a" * 64
        ),
        release_verification_identity=(
            "sha256:"
            + "b" * 64
        ),
    )

    assert obj.publication_attestation_identity.startswith(
        "sha256:"
    )

    assert obj.release_verification_identity.startswith(
        "sha256:"
    )
