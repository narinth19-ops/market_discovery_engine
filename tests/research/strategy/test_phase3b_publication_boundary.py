from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_publication_boundary_exists() -> None:
    from src.research.strategy.phase3b_publication_boundary import (
        Phase3BPublicationBoundary,
    )

    assert is_dataclass(
        Phase3BPublicationBoundary
    )


def test_phase3b_publication_boundary_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_publication_boundary import (
        Phase3BPublicationBoundary,
    )

    assert (
        Phase3BPublicationBoundary
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase3BPublicationBoundary
        )
    }

    assert names == {
        "release_chain_identity",
        "publication_identity",
    }


def test_phase3b_publication_boundary_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_publication_boundary import (
        Phase3BPublicationBoundary,
    )

    try:
        Phase3BPublicationBoundary(
            release_chain_identity="",
            publication_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_publication_boundary_preserves_release_chain_boundary() -> None:
    from src.research.strategy.phase3b_publication_boundary import (
        Phase3BPublicationBoundary,
    )

    obj = Phase3BPublicationBoundary(
        release_chain_identity=(
            "sha256:"
            + "a" * 64
        ),
        publication_identity=(
            "sha256:"
            + "b" * 64
        ),
    )

    assert obj.release_chain_identity.startswith(
        "sha256:"
    )

    assert obj.publication_identity.startswith(
        "sha256:"
    )
