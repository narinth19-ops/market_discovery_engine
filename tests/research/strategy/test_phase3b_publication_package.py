from __future__ import annotations

from dataclasses import fields, is_dataclass


def test_phase3b_publication_package_exists() -> None:
    from src.research.strategy.phase3b_publication_package import (
        Phase3BPublicationPackage,
    )

    assert is_dataclass(
        Phase3BPublicationPackage
    )


def test_phase3b_publication_package_is_frozen_identity_bound() -> None:
    from src.research.strategy.phase3b_publication_package import (
        Phase3BPublicationPackage,
    )

    assert (
        Phase3BPublicationPackage
        .__dataclass_params__
        .frozen
    )

    names = {
        field.name
        for field in fields(
            Phase3BPublicationPackage
        )
    }

    assert names == {
        "publication_identity",
        "publication_package_identity",
    }


def test_phase3b_publication_package_requires_sha256_identities() -> None:
    from src.research.strategy.phase3b_publication_package import (
        Phase3BPublicationPackage,
    )

    try:
        Phase3BPublicationPackage(
            publication_identity="",
            publication_package_identity="",
        )
    except ValueError:
        pass
    else:
        raise AssertionError(
            "noncanonical identities must fail"
        )


def test_phase3b_publication_package_preserves_publication_boundary() -> None:
    from src.research.strategy.phase3b_publication_package import (
        Phase3BPublicationPackage,
    )

    obj = Phase3BPublicationPackage(
        publication_identity=(
            "sha256:"
            + "a" * 64
        ),
        publication_package_identity=(
            "sha256:"
            + "b" * 64
        ),
    )

    assert obj.publication_identity.startswith(
        "sha256:"
    )

    assert obj.publication_package_identity.startswith(
        "sha256:"
    )
