from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_attestation_closure_exists() -> None:
    from src.research.strategy.phase3b_attestation_closure import (
        Phase3BAttestationClosure,
    )

    assert is_dataclass(
        Phase3BAttestationClosure
    )


def test_phase3b_attestation_closure_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_attestation_closure import (
        Phase3BAttestationClosure,
    )

    assert (
        Phase3BAttestationClosure
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase3BAttestationClosure
        )
    }

    assert names == {
        "release_verification_identity",
        "closure_identity",
    }


def test_phase3b_attestation_closure_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_attestation_closure import (
        Phase3BAttestationClosure,
    )

    try:
        Phase3BAttestationClosure(
            release_verification_identity="",
            closure_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_attestation_closure_preserves_release_verification_boundary() -> None:
    from src.research.strategy.phase3b_attestation_closure import (
        Phase3BAttestationClosure,
    )

    obj = Phase3BAttestationClosure(
        release_verification_identity=(
            "sha256:"
            + "a" * 64
        ),
        closure_identity=(
            "sha256:"
            + "b" * 64
        ),
    )

    assert obj.release_verification_identity.startswith(
        "sha256:"
    )

    assert obj.closure_identity.startswith(
        "sha256:"
    )
